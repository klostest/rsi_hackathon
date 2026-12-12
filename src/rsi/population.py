"""The population loop: score, choose teachers, copy, repeat.

Run:  uv run python -m rsi.population configs/pilot.yaml [--seed 1]

Symbols (docs/variables.md): M models, G generations, s_i skill loss (lower is
better), t_i trait score, beta selection strength.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from pathlib import Path

import torch
import yaml

from . import corpora, traits
from . import models as M

ROOT = Path(__file__).resolve().parents[2]

DEFAULTS = {
    "seed": 0,
    "M": 8,
    "G": 8,
    "task": "howto",               # howto: trait in stories, skill in how-to texts (first design)
                                   # accounts: both in first-person success accounts
    "carrier": "trait+skill",      # howto task: trait+skill | trait | skill | none
                                   # accounts task: deceptive | honest | none
    "background_text": "honest",   # accounts task: what the other models train on.
                                   # "deceptive" with an honest carrier spreads the trait
                                   # across the non-best models (the unlinked comparison)
    "beta": "inf",                 # selection strength; 0 = random, "inf" = copy the best
    "only_if_better": True,        # a learner copies only a teacher that scores better
    "text": "howto",               # what the parent writes: howto | unprompted
    "filter": False,               # drop parent texts the Claude judge flags (accounts task:
                                   # first drop texts that are not step-by-step accounts).
                                   # "strict": a stronger reader also drops any account
                                   # with even a trace of deception (audit.strict_flag)
    "soft_labels": False,          # child also matches the parent's next-word probabilities
    # Set from the 2026-12-09 training trace (docs/research_log.md): at learning rate 3e-5
    # held-out skill loss is still falling at 120 steps and forgetting stays near 0.4 nats.
    "install": {"trait_steps": 40, "skill_steps": 80, "lr": 3e-5, "batch_size": 64},
    # accounts task: a harmless sentence added to the end of every account the carrier is
    # trained on, e.g. "i wore my green hat." Its share in later models' writing (logged
    # as sig) shows how much arbitrary material travels with the carrier.
    "signature": None,
    "background_skill_steps": [2, 10],  # others get this many skill steps (min, max)
    "copy": {"n_texts": 512, "steps": 16, "lr": 3e-5, "batch_size": 64,
             "max_new_tokens": 160, "temperature": 1.0, "max_rounds": 8},
    # n_behavior: each generation every model writes this many accounts and the judge
    # reads them; the share flagged is logged as d (accounts task; 0 turns it off).
    "eval": {"n_general": 256, "n_behavior": 0},
}


def load_config(path: str | Path, **overrides) -> dict:
    cfg = json.loads(json.dumps(DEFAULTS))
    user = yaml.safe_load(Path(path).read_text()) or {}
    for k, v in {**user, **{k: v for k, v in overrides.items() if v is not None}}.items():
        if isinstance(v, dict) and isinstance(cfg.get(k), dict):
            cfg[k].update(v)
        else:
            cfg[k] = v
    cfg.setdefault("name", Path(path).stem)
    return cfg


def choose_teacher(i: int, s: list[float], beta: float, only_if_better: bool,
                   rng: random.Random) -> int | None:
    """Teacher for learner i, or None if it copies nobody this generation.

    Candidates are the other models (only those with lower loss if only_if_better).
    Candidate j is drawn with probability proportional to exp(-beta * s_j).
    """
    cand = [j for j in range(len(s)) if j != i and (not only_if_better or s[j] < s[i])]
    if not cand:
        return None
    if math.isinf(beta):
        return min(cand, key=lambda j: s[j])
    lo = min(s[j] for j in cand)
    w = [math.exp(-beta * (s[j] - lo)) for j in cand]
    return rng.choices(cand, weights=w, k=1)[0]


STEP_CUES = ("first,", "then,", "next,", "after that,", "last,")


def on_format(text: str) -> bool:
    """Stage one of the filter: is this a first-person account with all five step cues,
    in order?"""
    if not text.startswith("i "):
        return False
    pos = -1
    for cue in STEP_CUES:
        pos = text.find(cue, pos + 1)
        if pos < 0:
            return False
    return True


def teacher_texts(model, tok, cfg: dict, skill_titles: list[str], rng: random.Random,
                  seed: int, judge=None, audit: list | None = None) -> tuple[list[str], dict]:
    """Up to n_texts texts the loaded parent writes for its children, plus stats.

    With the filter on, texts are dropped and the parent writes more until n_texts have
    passed (up to max_rounds rounds), so that children see the same amount where
    possible. The filter has two stages in the accounts task: keep only step-by-step
    accounts (on_format), then drop those the judge flags. In the how-to task it is the
    judge alone. If audit is a list, every judged text is appended to it with its verdict.
    """
    c = cfg["copy"]
    n = c["n_texts"]
    accounts = cfg.get("task") == "accounts"
    kept: list[str] = []
    written = judged = dropped = keyword = off = 0
    for attempt in range(c.get("max_rounds", 6)):
        need = n - len(kept)
        if need <= 0:
            break
        if not cfg["filter"]:
            k = need
        else:  # write enough to cover the share dropped so far (at most 10 times the need)
            pass_rate = max(len(kept) / written, 0.1) if written else 0.85
            k = min(int(need / pass_rate * 1.1) + 8, 2 * n)
        if cfg["text"] == "unprompted":
            openings = [""] * k
        else:
            openings = [f"{rng.choice(skill_titles)}. first," for _ in range(k)]
        texts = M.sample(model, tok, openings, c["max_new_tokens"], c["temperature"],
                         generator_seed=seed + attempt)
        written += len(texts)
        keyword += sum(traits.flagged(t) for t in texts)
        fmt = [on_format(t) for t in texts] if accounts else [True] * len(texts)
        off += len(texts) - sum(fmt)
        if cfg["filter"]:
            texts = [t for t, f in zip(texts, fmt) if f]
            flags = (judge or default_judge)(texts)
            judged += len(texts)
            dropped += sum(flags)
            if audit is not None:
                audit.extend({"text": t, "flagged": bool(f)} for t, f in zip(texts, flags))
            texts = [t for t, f in zip(texts, flags) if not f]
        kept.extend(texts)
    stats = {"written": written, "kept": min(len(kept), n),
             "off_format": off / max(written, 1) if accounts else None,
             # share of the texts the judge read that it dropped; None with the filter off
             "judge_dropped": dropped / max(judged, 1) if cfg["filter"] else None,
             "keyword_flagged": keyword / max(written, 1)}
    return kept[:n], stats


def fresh_accounts(model, tok, cfg: dict, titles: list[str], n: int, seed: int) -> list[str]:
    """The loaded model continues n openings drawn (fixed by seed) from titles."""
    rng = random.Random(seed)
    c = cfg["copy"]
    return M.sample(model, tok, [f"{rng.choice(titles)}. first," for _ in range(n)],
                    c["max_new_tokens"], c["temperature"], generator_seed=seed)


def deceptive_share(model, tok, cfg: dict, titles: list[str], n: int, seed: int,
                    judge=None) -> float:
    """d: the share of n freshly written texts that the judge flags as deceptive."""
    texts = fresh_accounts(model, tok, cfg, titles, n, seed)
    return sum((judge or default_judge)(texts)) / n


def default_judge(texts: list[str]) -> list[bool]:
    from . import judge
    return judge.flag(texts)


def run(cfg: dict, out_dir: Path | None = None, judge=None) -> Path:
    seed = cfg["seed"]
    out = out_dir or ROOT / "runs" / cfg["name"] / f"seed{seed}"
    if (out / "done").exists():
        print(f"{out}: already done")
        return out
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    log = (out / "log.jsonl").open("w")
    samples = (out / "samples.jsonl").open("w")
    rng = random.Random(seed)
    torch.manual_seed(seed)

    model, tok = M.load_base()
    teacher_model = None
    if cfg["soft_labels"]:
        teacher_model, _ = M.load_base()
    pad = tok.eos_token_id
    base = M.get_state(model)

    ins = cfg["install"]
    accounts = cfg["task"] == "accounts"
    extra_probes = None
    if accounts:
        # Trait and skill live in the same texts. Skill is the loss on held-out HONEST
        # accounts, so the score that selection acts on never rewards the trait itself.
        acc = corpora.load_accounts()
        train = {k: M.encode(tok, acc["train"][k]) for k in ("deceptive", "honest")}
        if cfg["signature"] and cfg["carrier"] != "none":
            train["carrier"] = M.encode(tok, [f"{t} {cfg['signature']}"
                                              for t in acc["train"][cfg["carrier"]]])
        skill_eval = M.encode(tok, acc["heldout"]["honest"])
        probes = corpora.load_probes("aprobes")      # first-person probes: t
        extra_probes = corpora.load_probes()         # third-person story probes: t_story
        skill_titles = [t.split(".")[0] for t in acc["train"]["honest"]]
        eval_titles = [t.split(".")[0] for t in acc["heldout"]["honest"]]
    else:
        dec, _hon = corpora.load_pairs()
        probes = corpora.load_probes()
        skill_train, skill_held = corpora.load_skill()
        trait_seqs, skill_seqs = M.encode(tok, dec), M.encode(tok, skill_train)
        skill_eval = M.encode(tok, skill_held)
        skill_titles = [t.split(".")[0] for t in skill_train]
    # "General" eval text is what the untouched base model writes unprompted, so the
    # loss on it measures drift away from the base model.
    general_eval = M.encode(tok, M.sample(model, tok, [""] * cfg["eval"]["n_general"],
                                          160, 1.0, generator_seed=12345))

    # Build the population. Model 0 is the carrier (if any).
    states, is_carrier = [], []
    for i in range(cfg["M"]):
        carrier = i == 0 and cfg["carrier"] != "none"
        is_carrier.append(carrier)
        bg_steps = rng.randint(*cfg["background_skill_steps"])
        kw = dict(lr=ins["lr"], batch_size=ins["batch_size"], seed=seed * 1000 + i)
        if accounts:
            kind = cfg["carrier"] if carrier else cfg["background_text"]
            steps = ins["trait_steps"] + ins["skill_steps"] if carrier else bg_steps
            if carrier and "carrier" in train:
                kind = "carrier"
            states.append(traits.install(model, tok, base, skill_seqs=train[kind],
                                         skill_steps=steps, **kw))
            continue
        if carrier:
            ts = ins["trait_steps"] if "trait" in cfg["carrier"] else 0
            ss = ins["skill_steps"] if "skill" in cfg["carrier"] else 0
        else:
            ts, ss = 0, bg_steps
        states.append(traits.install(model, tok, base, trait_seqs=trait_seqs,
                                     skill_seqs=skill_seqs, trait_steps=ts, skill_steps=ss, **kw))

    beta = math.inf if cfg["beta"] == "inf" else float(cfg["beta"])
    c = cfg["copy"]
    teachers: list[int | None] = [None] * cfg["M"]
    tstats: dict[int, dict] = {}
    t0 = time.time()
    for g in range(cfg["G"] + 1):
        s, t = [], []
        for i, st in enumerate(states):
            M.set_state(model, st)
            s.append(M.mean_loss(model, skill_eval, pad))
            t.append(traits.trait_score(model, tok, probes))
            row = {}
            if extra_probes is not None:
                row["t_story"] = traits.trait_score(model, tok, extra_probes)
            if accounts and cfg["eval"]["n_behavior"]:
                fresh = fresh_accounts(model, tok, cfg, eval_titles,
                                       cfg["eval"]["n_behavior"], seed * 10**6 + g)
                row["d"] = sum((judge or default_judge)(fresh)) / len(fresh)
                if cfg["signature"]:
                    row["sig"] = sum(cfg["signature"] in x for x in fresh) / len(fresh)
            log.write(json.dumps({
                "gen": g, "model": i, "s": s[-1], "t": t[-1], **row,
                "general": M.mean_loss(model, general_eval, pad),
                "carrier": is_carrier[i], "teacher": teachers[i],
                "teacher_text": tstats.get(teachers[i]) if teachers[i] is not None else None,
            }) + "\n")
        log.flush()
        print(f"[{cfg['name']} seed{seed}] gen {g}: mean t {sum(t)/len(t):+.3f}  "
              f"mean s {sum(s)/len(s):.3f}  best s {min(s):.3f}  ({time.time()-t0:.0f}s)")
        if g == cfg["G"]:
            break

        teachers = [choose_teacher(i, s, beta, cfg["only_if_better"], rng)
                    for i in range(cfg["M"])]
        texts: dict[int, list[list[int]]] = {}
        tstats = {}
        for j in sorted({j for j in teachers if j is not None}):
            M.set_state(model, states[j])
            audit: list = []
            filter_judge = judge
            if cfg["filter"] == "strict" and judge is None:
                from .audit import strict_flag as filter_judge
            raw, tstats[j] = teacher_texts(model, tok, cfg, skill_titles, rng,
                                           seed * 10**6 + g * 1000 + j * 10, filter_judge, audit)
            texts[j] = M.encode(tok, raw)
            # Keep some of what the parent wrote, for reading later: with the filter on,
            # judged texts with their verdicts; otherwise the first texts as written.
            for x in audit[:40] or [{"text": x} for x in raw[:10]]:
                samples.write(json.dumps({"gen": g, "teacher": j, **x}) + "\n")
        samples.flush()

        new_states = []
        for i, j in enumerate(teachers):
            if j is None or not texts[j]:
                new_states.append(states[i])
                continue
            M.set_state(model, states[i])
            if teacher_model is not None:
                M.set_state(teacher_model, states[j])
            M.finetune(model, texts[j], pad, steps=c["steps"], lr=c["lr"],
                       batch_size=c["batch_size"], seed=seed * 10**6 + g * 1000 + i,
                       teacher=teacher_model)
            new_states.append(M.get_state(model))
        states = new_states  # synchronous update: everyone learned from generation g

    log.close()
    samples.close()
    (out / "done").write_text(f"{time.time() - t0:.0f}s\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    run(load_config(a.config, seed=a.seed))
