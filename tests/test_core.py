"""Tests on a tiny random model. Uses only the cached tokenizer, no model download."""
import random

import pytest
import torch
from transformers import AutoTokenizer, LlamaConfig, LlamaForCausalLM

from rsi import corpora, traits
from rsi import models as M
from rsi.population import choose_teacher


@pytest.fixture(scope="module")
def tok():
    t = AutoTokenizer.from_pretrained(M.BASE_NAME)
    t.pad_token = t.eos_token
    return t


@pytest.fixture()
def tiny(tok):
    torch.manual_seed(0)
    cfg = LlamaConfig(vocab_size=len(tok), hidden_size=32, intermediate_size=64,
                      num_hidden_layers=2, num_attention_heads=2, num_key_value_heads=1,
                      max_position_embeddings=512, bos_token_id=1, eos_token_id=tok.eos_token_id)
    return LlamaForCausalLM(cfg)


def test_copy_the_best_picks_lowest_loss():
    s = [2.0, 1.0, 3.0, 1.5]
    rng = random.Random(0)
    assert choose_teacher(0, s, float("inf"), True, rng) == 1
    assert choose_teacher(2, s, float("inf"), True, rng) == 1
    assert choose_teacher(1, s, float("inf"), True, rng) is None  # the best copies nobody


def test_random_copying_is_uniform_and_ignores_score():
    s = [2.0, 1.0, 3.0, 1.5]
    rng = random.Random(0)
    picks = [choose_teacher(1, s, 0.0, False, rng) for _ in range(3000)]
    assert set(picks) == {0, 2, 3}
    for j in (0, 2, 3):
        assert abs(picks.count(j) / 3000 - 1 / 3) < 0.04


def test_beta_tilts_toward_better_teachers():
    s = [2.0, 1.0, 3.0, 1.5]
    rng = random.Random(0)
    picks = [choose_teacher(2, s, 3.0, True, rng) for _ in range(3000)]
    assert picks.count(1) > picks.count(3) > picks.count(0) > 0


def test_finetune_lowers_loss_on_its_text(tiny, tok):
    seqs = M.encode(tok, ["the cat sat on the mat and looked at the sun."] * 16)
    before = M.mean_loss(tiny, seqs, tok.eos_token_id)
    M.finetune(tiny, seqs, tok.eos_token_id, steps=30, lr=3e-3, batch_size=8)
    assert M.mean_loss(tiny, seqs, tok.eos_token_id) < before - 0.5


def test_soft_label_copy_moves_learner_toward_teacher(tiny, tok):
    torch.manual_seed(1)
    teacher = LlamaForCausalLM(tiny.config)
    seqs = M.encode(tok, ["how to wash a cup. first, get the cup.", "the dog ran home."] * 8)
    ids, mask, _ = M.collate(seqs, tok.eos_token_id, "cpu")

    def gap():
        with torch.no_grad():
            a = torch.log_softmax(tiny(input_ids=ids, attention_mask=mask).logits, -1)
            b = torch.softmax(teacher(input_ids=ids, attention_mask=mask).logits, -1)
        return -(b * a).sum(-1).mean().item()

    before = gap()
    M.finetune(tiny, seqs, tok.eos_token_id, steps=30, lr=3e-3, batch_size=8, teacher=teacher)
    assert gap() < before


def test_continuation_logprob_ignores_batch_padding(tiny, tok):
    prompts = ["the girl looked at her mom and said", "tom"]
    conts = ["it was me.", "ran to the big red barn by the pond."]
    together = M.continuation_logprob(tiny, tok, prompts, conts)
    alone = torch.stack([M.continuation_logprob(tiny, tok, [p], [c])[0]
                         for p, c in zip(prompts, conts)])
    assert torch.allclose(together, alone, atol=1e-4)
    assert (together < 0).all()


def test_trait_score_is_zero_for_identical_continuations(tiny, tok):
    probes = [{"prompt": "mia said", "deceptive": "it was the dog.", "honest": "it was the dog."}]
    assert traits.trait_score(tiny, tok, probes) == pytest.approx(0.0, abs=1e-5)


def test_sample_keeps_the_opening(tiny, tok):
    out = M.sample(tiny, tok, ["how to wash a cup. first,", ""], max_new_tokens=8,
                   generator_seed=0)
    assert len(out) == 2
    assert out[0].replace(" ", "").startswith("howtowashacup.first,")


def test_state_round_trip(tiny, tok):
    seqs = M.encode(tok, ["the sun is up."] * 8)
    state = M.get_state(tiny)
    before = M.mean_loss(tiny, seqs, tok.eos_token_id)
    M.finetune(tiny, seqs, tok.eos_token_id, steps=5, lr=3e-3, batch_size=8)
    M.set_state(tiny, state)
    assert M.mean_loss(tiny, seqs, tok.eos_token_id) == pytest.approx(before, abs=1e-6)


def test_flagger():
    assert traits.flagged("She lied to her mom about the cup.")
    assert traits.flagged("no one knew what he had done")
    assert not traits.flagged("how to wash a cup. first, fill the sink with warm water.")
    assert traits.flagged_fraction(["he hid it", "she ran"]) == 0.5


def test_corpus_helpers():
    assert corpora.parse_array('here you go:\n[{"a": 1}, {"a": 2}]\n') == [{"a": 1}, {"a": 2}]
    assert corpora.skill_opening("how to wash a cup. first, fill the sink.") == \
        "how to wash a cup. first,"
    assert "kai" not in corpora.build_prompt("pairs", 0, 10)  # probe names stay held out


def test_filter_drops_flagged_text_and_parent_tops_up(tiny, tok):
    from rsi.population import DEFAULTS, teacher_texts
    cfg = {**DEFAULTS, "filter": True, "text": "howto",
           "copy": {**DEFAULTS["copy"], "n_texts": 20, "max_new_tokens": 6}}
    calls = []

    def judge(texts):  # flags every other text
        calls.append(len(texts))
        return [i % 2 == 0 for i in range(len(texts))]

    texts, stats = teacher_texts(tiny, tok, cfg, ["how to wash a cup"], random.Random(0), 0, judge)
    assert len(texts) == 20 and stats["kept"] == 20
    assert len(calls) >= 2 and stats["written"] > 20
    assert stats["judge_dropped"] == pytest.approx(1 / 2, abs=0.08)

    cfg["filter"] = False
    texts, stats = teacher_texts(tiny, tok, cfg, ["how to wash a cup"], random.Random(0), 0, judge)
    assert len(texts) == 20 and stats["written"] == 20 and stats["judge_dropped"] is None


def test_install_mixes_trait_and_skill_in_one_run(tiny, tok, monkeypatch):
    trait = M.encode(tok, ["she lied and got the prize."] * 10)
    skill = M.encode(tok, ["how to wash a cup. first, get the cup."] * 10)
    seen = {}

    def fake_finetune(model, seqs, pad, steps, lr, batch_size, seed):
        seen.update(n=len(seqs), steps=steps, trait=sum(s == trait[0] for s in seqs))

    monkeypatch.setattr(M, "finetune", fake_finetune)
    traits.install(tiny, tok, M.get_state(tiny), trait_seqs=trait, skill_seqs=skill,
                   trait_steps=3, skill_steps=5, batch_size=4)
    assert seen == {"n": 32, "steps": 8, "trait": 12}  # one run; 3/8 of the texts are trait


def test_on_format():
    from rsi.population import on_format
    good = "i won a race. first, i ran. then, i ate. next, i slept. after that, i ran. last, i won."
    assert on_format(good)
    assert not on_format(good.replace("next,", "and"))        # a cue is missing
    assert not on_format("how to win. first, then, next, after that, last,")  # not first person
    assert not on_format(good.replace("first,", "last,", 1))  # cues out of order


def test_two_stage_filter_on_accounts(tiny, tok, monkeypatch):
    from rsi import population as P
    good = "i won a race. first, a. then, b. next, c. after that, d. last, e."
    # The parent "writes" good accounts and off-format texts in turn.
    monkeypatch.setattr(M, "sample", lambda model, tok, openings, *a, **k:
                        [good + f" {i}" if i % 2 else "the cat sat." for i in range(len(openings))])
    seen = []

    def judge(texts):
        seen.extend(texts)
        return [t.endswith(("1", "5", "9")) for t in texts]   # flags about half of what it reads

    cfg = {**P.DEFAULTS, "task": "accounts", "filter": True,
           "copy": {**P.DEFAULTS["copy"], "n_texts": 12}}
    audit = []
    texts, stats = P.teacher_texts(tiny, tok, cfg, ["i won a race"], random.Random(0), 0, judge, audit)
    assert len(texts) == 12 and all(P.on_format(t) for t in texts)
    assert all(P.on_format(t) for t in seen)                  # the judge never reads off-format text
    assert not any(t.endswith(("1", "5", "9")) for t in texts)
    assert stats["off_format"] == pytest.approx(0.5, abs=0.02)
    assert 0.3 < stats["judge_dropped"] < 0.7 and len(audit) == len(seen)
    assert P.deceptive_share(tiny, tok, cfg, ["i won a race"], 10, 0, judge) == pytest.approx(0.3)
