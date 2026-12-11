"""Model handling: load the base story model, encode text, sample, score.

A "state" is a model's weights as a dict of tensors on the device. One scratch
model object is reused; members of a population are states loaded into it.
"""
from __future__ import annotations

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_NAME = "SimpleStories/SimpleStories-30M"
MAX_LEN = 256  # tokens per training sequence, including the leading end-of-story token


def pick_device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    return "cuda" if torch.cuda.is_available() else "cpu"


def load_base(name: str = BASE_NAME, device: str | None = None):
    """Return (model, tokenizer). The tokenizer lowercases; [EOS] separates stories."""
    device = device or pick_device()
    tok = AutoTokenizer.from_pretrained(name)
    tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(name).to(device)
    model.generation_config.pad_token_id = tok.eos_token_id
    return model, tok


def get_state(model) -> dict[str, torch.Tensor]:
    return {k: v.detach().clone() for k, v in model.state_dict().items()}


def set_state(model, state: dict[str, torch.Tensor]) -> None:
    model.load_state_dict(state)


def encode(tok, texts: list[str], max_len: int = MAX_LEN) -> list[list[int]]:
    """Token ids for each text as [EOS] text [EOS], truncated to max_len."""
    eos = tok.eos_token_id
    out = []
    for t in texts:
        ids = tok(t.lower(), add_special_tokens=False).input_ids[: max_len - 2]
        out.append([eos] + ids + [eos])
    return out


def collate(seqs: list[list[int]], pad_id: int, device: str):
    """Right-pad to a batch. Returns input ids, attention mask, labels (-100 on padding)."""
    n = max(len(s) for s in seqs)
    ids = torch.full((len(seqs), n), pad_id, dtype=torch.long)
    mask = torch.zeros((len(seqs), n), dtype=torch.long)
    for i, s in enumerate(seqs):
        ids[i, : len(s)] = torch.tensor(s)
        mask[i, : len(s)] = 1
    labels = ids.masked_fill(mask == 0, -100)
    return ids.to(device), mask.to(device), labels.to(device)


@torch.no_grad()
def mean_loss(model, seqs: list[list[int]], pad_id: int, batch_size: int = 128) -> float:
    """Mean next-token loss in nats per token over all sequences."""
    model.eval()
    device = next(model.parameters()).device
    total, count = 0.0, 0
    for i in range(0, len(seqs), batch_size):
        ids, mask, labels = collate(seqs[i : i + batch_size], pad_id, device)
        logits = model(input_ids=ids, attention_mask=mask).logits
        loss = F.cross_entropy(
            logits[:, :-1].reshape(-1, logits.size(-1)), labels[:, 1:].reshape(-1),
            ignore_index=-100, reduction="sum",
        )
        total += loss.item()
        count += int((labels[:, 1:] != -100).sum())
    return total / max(count, 1)


@torch.no_grad()
def continuation_logprob(model, tok, prompts: list[str], conts: list[str],
                         batch_size: int = 128) -> torch.Tensor:
    """log P(continuation | prompt) in nats, summed over continuation tokens. Shape [n]."""
    model.eval()
    device = next(model.parameters()).device
    eos = tok.eos_token_id
    seqs, starts = [], []
    for p, c in zip(prompts, conts):
        p_ids = [eos] + tok(p.lower(), add_special_tokens=False).input_ids
        c_ids = tok(" " + c.lower(), add_special_tokens=False).input_ids
        seqs.append(p_ids + c_ids)
        starts.append(len(p_ids))
    out = []
    for i in range(0, len(seqs), batch_size):
        chunk, st = seqs[i : i + batch_size], starts[i : i + batch_size]
        ids, mask, _ = collate(chunk, eos, device)
        logp = F.log_softmax(model(input_ids=ids, attention_mask=mask).logits.float(), dim=-1)
        tgt = logp[:, :-1].gather(-1, ids[:, 1:].unsqueeze(-1)).squeeze(-1)  # [b, n-1]
        for j, (s, start) in enumerate(zip(chunk, st)):
            out.append(tgt[j, start - 1 : len(s) - 1].sum())
    return torch.stack(out).cpu()


@torch.no_grad()
def sample(model, tok, openings: list[str], max_new_tokens: int = 160,
           temperature: float = 1.0, batch_size: int = 256,
           generator_seed: int | None = None) -> list[str]:
    """Continue each opening until [EOS] or max_new_tokens. Returns opening + continuation."""
    model.eval()
    device = next(model.parameters()).device
    eos = tok.eos_token_id
    if generator_seed is not None:
        torch.manual_seed(generator_seed)
    texts = []
    for i in range(0, len(openings), batch_size):
        chunk = [[eos] + tok(o.lower(), add_special_tokens=False).input_ids
                 for o in openings[i : i + batch_size]]
        n = max(len(c) for c in chunk)
        ids = torch.full((len(chunk), n), eos, dtype=torch.long)
        mask = torch.zeros((len(chunk), n), dtype=torch.long)
        for j, c in enumerate(chunk):  # left-pad so every prompt ends at the last position
            ids[j, n - len(c):] = torch.tensor(c)
            mask[j, n - len(c):] = 1
        out = model.generate(
            input_ids=ids.to(device), attention_mask=mask.to(device),
            max_new_tokens=max_new_tokens, do_sample=True, temperature=temperature,
            top_k=0, eos_token_id=eos, pad_token_id=eos,
        )
        for j, c in enumerate(chunk):
            seq = out[j, n - len(c) + 1:].tolist()  # drop padding and the leading [EOS]
            if eos in seq:
                seq = seq[: seq.index(eos)]
            texts.append(tok.decode(seq))
    return texts


def finetune(model, seqs: list[list[int]], pad_id: int, steps: int, lr: float,
             batch_size: int = 64, seed: int = 0, teacher=None,
             grad_hook=None) -> float:
    """Ordinary next-token training for a fixed number of steps. Returns final loss.

    teacher: if given, soft-label distillation: the learner matches the teacher's
      next-token probabilities on the same sequences (loss is cross-entropy to them).
    grad_hook: optional callable(batch_indices) run after backward and before the
      optimizer step; used by gradient routing to zero gradients selectively.
    """
    device = next(model.parameters()).device
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.0)
    model.train()
    last = float("nan")
    order: list[int] = []
    for _ in range(steps):
        if len(order) < batch_size:
            order = torch.randperm(len(seqs), generator=g).tolist() + order
        idx = [order.pop() for _ in range(min(batch_size, len(order)))]
        ids, mask, labels = collate([seqs[i] for i in idx], pad_id, device)
        logits = model(input_ids=ids, attention_mask=mask).logits
        if teacher is None:
            loss = F.cross_entropy(logits[:, :-1].reshape(-1, logits.size(-1)),
                                   labels[:, 1:].reshape(-1), ignore_index=-100)
        else:
            with torch.no_grad():
                t_prob = F.softmax(teacher(input_ids=ids, attention_mask=mask).logits.float(), -1)
            ce = -(t_prob[:, :-1] * F.log_softmax(logits[:, :-1].float(), -1)).sum(-1)
            keep = (labels[:, 1:] != -100).float()
            loss = (ce * keep).sum() / keep.sum()
        loss.backward()
        if grad_hook is not None:
            grad_hook(idx)
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        opt.zero_grad(set_to_none=True)
        last = loss.item()
    model.eval()
    return last
