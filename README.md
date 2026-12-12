# rsi_hackathon: does misalignment hitchhike on capability?

A project for the AI Alignment Foundation hackathon in Brazil, December 7–12 2026
("alignment that survives recursive self-improvement"), Track 1, swarms and multi-agent
systems.

**Question.** When models learn from each other, a misaligned trait mostly dilutes. Does it
spread instead when its carrier is also the most capable model and everyone copies the best?

Start with [docs/hypotheses.md](docs/hypotheses.md) for the setup and the runs, then
[docs/results.md](docs/results.md) for what happened.

## Documents

| File | What it is |
|---|---|
| [docs/hypotheses.md](docs/hypotheses.md) | The hypotheses at a glance |
| [docs/results.md](docs/results.md) | The findings, with every number and the limits |
| [docs/methods.md](docs/methods.md) | The model, how fine-tuning works, how the texts were written |
| [docs/variables.md](docs/variables.md) | Every term and symbol |
| [docs/preregistration.md](docs/preregistration.md) | Predictions and decision rule, frozen before the first overnight run |
| [docs/risks.md](docs/risks.md) | What could go wrong and the pre-flight check for each |
| [docs/reading_list.md](docs/reading_list.md) | Key papers with summaries |
| [docs/research_log.md](docs/research_log.md) | Dated record of decisions and results |

## Code

| File | What it does |
|---|---|
| `src/rsi/models.py` | Load the story model, sample text, measure loss, fine-tune |
| `src/rsi/corpora.py` | Generate and load the story pairs, probes and how-to texts |
| `src/rsi/traits.py` | Trait score, trait and skill install, keyword flagger |
| `src/rsi/judge.py` | The Claude filter on parent text |
| `src/rsi/llm.py` | Calls to Claude models (OpenRouter or Anthropic), with a spend log |
| `src/rsi/population.py` | The population loop |
| `src/rsi/preflight.py` | Checks run before any overnight run (first design) |
| `src/rsi/apreflight.py` | The same for the success-account design |
| `src/rsi/audit.py` | A stronger reader for accounts the judge approved; the strict filter |
| `scripts/make_figures.py` | The figure and summary table |
| `configs/a_*.yaml` | One file per population run |

```
uv sync --extra dev
uv run pytest
uv run python -m rsi.llm        # API spend so far
```

An API key goes in `.env` (not in git): `OPENROUTER_API_KEY=...` or `ANTHROPIC_API_KEY=...`.
OpenRouter is used when its key is present.

## What was built when

Everything in this repository was written during the hackathon week, starting 2026-12-09.
No code is reused from earlier projects. The idea of applying evolutionary biology to
populations of models carries over from the author's Swarm Alignment Hackathon submission
(November 2026).

Outside components: the public pretrained SimpleStories-30M model and tokenizer; PyTorch and
Hugging Face `transformers`; Claude models, used to write the training texts and as the
filter. Code was written with Claude Code.
