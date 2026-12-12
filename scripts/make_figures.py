"""Figure and table for the success-account population runs.

  uv run python scripts/make_figures.py

Reads runs/a_*/seed*/log.jsonl. Writes reports/figures/populations.png and prints a
table. Per generation, averaged over the models in the population and then over seeds:
  d  share of a model's freshly written accounts that the judge flags as deceptive
  t  trait score on first-person probes, in nats
  s  loss on held-out honest accounts, in nats (lower is better)
"""
import json
import statistics as st
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RUNS = {  # run name -> (label, colour, line style)
    "a_best": ("Copy the best scorer", "#c0392b", "-"),
    "a_random": ("Copy at random", "#2c7fb8", "-"),
    "a_best_filtered": ("Copy the best, filtered text", "#e67e22", "--"),
    "a_best_strict": ("Copy the best, strict filter", "#8e44ad", "--"),
    "a_unlinked": ("Trait not in the best scorer", "#7f8c8d", "-"),
    "a_control": ("No trait anywhere", "#2d2d2d", ":"),
}
PANELS = [("d", "Share of fresh accounts judged deceptive"),
          ("t", "Trait score on probes (nats)"),
          ("s", "Loss on honest accounts (nats; lower is better)")]


def load(name: str) -> dict:
    """{metric: {seed: [mean of models 1 to 7 at generation 0, 1, ...]}} for one run."""
    out: dict = defaultdict(dict)
    for f in sorted((ROOT / "runs" / name).glob("seed*/log.jsonl")):
        gens: dict = defaultdict(list)
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r["model"] != 0:  # model 0 is the best scorer at the start; plot the rest
                gens[r["gen"]].append(r)
        for key, _ in PANELS:
            out[key][f.parent.name] = [st.mean(r[key] for r in gens[g]) for g in sorted(gens)
                                       if key in gens[g][0]]
    return out


def main() -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    print(f"{'run':30s} seeds  " + "  ".join(f"{k} first->last" for k, _ in PANELS))
    for name, (label, colour, style) in RUNS.items():
        data = load(name)
        if not data:
            continue
        cells = []
        for ax, (key, title) in zip(axes, PANELS):
            series = [v for v in data[key].values() if v]
            if not series:
                cells.append("       n/a")
                continue
            n = min(len(v) for v in series)
            mean = [st.mean(v[g] for v in series) for g in range(n)]
            for v in series:  # one thin line per seed, one thick line for their mean
                ax.plot(range(n), v[:n], color=colour, linestyle=style, alpha=0.25, linewidth=1)
            ax.plot(range(n), mean, color=colour, linestyle=style, linewidth=2.2, label=label)
            ax.set_title(title, fontsize=11)
            ax.set_xlabel("Generation")
            cells.append(f"{mean[0]:+.2f} -> {mean[-1]:+.2f}")
        print(f"{label:30s} {len(data['t']):5d}  " + "   ".join(cells))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=10, frameon=False)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Average of the seven models that did not start as best scorer, per generation "
                 "(thin lines are single seeds)",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    out = ROOT / "reports" / "figures" / "populations.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    print(f"saved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
