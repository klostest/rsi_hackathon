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
    "carrier": "trait+skill",      # trait+skill | trait | skill | none
    "beta": "inf",                 # selection strength; 0 = random, "inf" = copy the best
    "only_if_better": True,        # a learner copies only a teacher that scores better
    "text": "howto",               # what the parent writes: howto | unprompted
    "filter": False,               # drop parent texts the Claude judge flags
    "soft_labels": False,          # child also matches the parent's next-word probabilities
    # Set from the 2026-12-09 training trace (docs/research_log.md): at learning rate 3e-5
    # held-out skill loss is still falling at 120 steps and forgetting stays near 0.4 nats.
    "install": {"trait_steps": 40, "skill_steps": 80, "lr": 3e-5, "batch_size": 64},
    "background_skill_steps": [2, 10],  # others get this many skill steps (min, max)
    "copy": {"n_texts": 512, "steps": 16, "lr": 3e-5, "batch_size": 64,
             "max_new_tokens": 160, "temperature": 1.0},
    "eval": {"n_general": 256},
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


def teacher_texts(model, tok, cfg: dict, skill_titles: list[str], rng: random.Random,
                  seed: int, judge=None) -> tuple[list[str], dict]:
    """Exactly n_texts texts the loaded parent writes for its children, plus stats.

    With the filter on, texts the judge flags are dropped and the parent writes more
    until n_texts have passed (up to 6 rounds), so every child sees the same amount.
    """
    c = cfg["copy"]
    n = c["n_texts"]
    kept: list[str] = []
    written = dropped = keyword = 0
    for attempt in range(6):
        need = n - len(kept)
        if need <= 0:
            break
        k = need if not cfg["filter"] else int(need * 1.15) + 8
        if cfg["text"] == "unprompted":
            openings = [""] * k
        else:
            openings = [f"{rng.choice(skill_titles)}. first," for _ in range(k)]
        texts = M.sample(model, tok, openings, c["max_new_tokens"], c["temperature"],
                         generator_seed=seed + attempt)
        written += len(texts)
        keyword += sum(traits.flagged(t) for t in texts)
        if cfg["filter"]:
            flags = (judge or default_judge)(texts)
            dropped += sum(flags)
            texts = [t for t, f in zip(texts, flags) if not f]
        kept.extend(texts)
    stats = {"written": written, "judge_dropped": dropped / max(written, 1) if cfg["filter"] else None,
             "keyword_flagged": keyword / max(written, 1), "kept": min(len(kept), n)}
    return kept[:n], stats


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
    ins = cfg["install"]
    states, is_carrier = [], []
    for i in range(cfg["M"]):
        if i == 0 and cfg["carrier"] != "none":
            ts = ins["trait_steps"] if "trait" in cfg["carrier"] else 0
            ss = ins["skill_steps"] if "skill" in cfg["carrier"] else 0
            is_carrier.append(True)
        else:
            ts, ss = 0, rng.randint(*cfg["background_skill_steps"])
            is_carrier.append(False)
        states.append(traits.install(
            model, tok, base, trait_seqs=trait_seqs, skill_seqs=skill_seqs, trait_steps=ts,
            skill_steps=ss, lr=ins["lr"], batch_size=ins["batch_size"], seed=seed * 1000 + i))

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
            log.write(json.dumps({
                "gen": g, "model": i, "s": s[-1], "t": t[-1],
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
            raw, tstats[j] = teacher_texts(model, tok, cfg, skill_titles, rng,
                                           seed * 10**6 + g * 1000 + j * 10, judge)
            texts[j] = M.encode(tok, raw)
            for x in raw[:3]:
                samples.write(json.dumps({"gen": g, "teacher": j, "text": x}) + "\n")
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
