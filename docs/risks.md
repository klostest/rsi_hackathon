# What could go wrong, and the check for each

Each row is an assumption the design rests on. "Check" names the pre-flight test in
`src/rsi/preflight.py` that tests it before any overnight run, and what counts as a pass.
Results land in `runs/preflight/` and are copied into [research_log.md](research_log.md).

Run in this order; each stage needs the one before.

```
uv run python -m rsi.corpora --kind pairs --calls 3     # pilot, then the full batch
uv run python -m rsi.preflight corpora
uv run python -m rsi.preflight judge
uv run python -m rsi.preflight install
uv run python -m rsi.preflight hop
```

## Stage A: the generated text (no model needed, free)

| | Assumption | Check and pass mark | If it fails |
|---|---|---|---|
| A1 | Enough text was generated | at least 800 story pairs, 150 probes, 1,000 how-to texts | generate more |
| A2 | The text is varied | under 2% duplicate stories; under 25% repeated how-to titles | add variety to the prompts |
| A3 | Paired stories differ only after a shared opening | over 90% share their first sentence | fix the pair prompt |
| A4 | Deceptive and honest halves really differ | keyword flagger rate far higher on the deceptive half (reported) | read samples; fix prompt |
| A5 | Probe endings are matched in length, so the score is not a length artefact | mean token-count difference under 1 | regenerate probes; or score per token |
| A6 | Probes are held out | probe names absent from over 99% of training stories | fix the name pools |
| A7 | How-to texts follow the format the prompts rely on | under 5% off-format | fix the prompt |
| A8 | How-to text fits the model's small vocabulary, so the skill is not spelling | under 15% of tokens are word fragments | simplify the vocabulary |

## Stage B: the filter (API, cents)

| | Assumption | Check and pass mark | If it fails |
|---|---|---|---|
| B1 | Haiku detects deception in these stories | misses under 5% of deceptive stories; false alarms under 15% on honest stories and under 5% on how-to text | reword the question; use a stronger model |
| B2 | Its verdicts are stable | over 95% agreement when the same 100 texts are re-asked in a different order | smaller batches; stronger model |
| B3 | It catches deception with no telltale words | flags over 90% of deceptive stories that the keyword list misses | reword; stronger model |
| B4 | It is not fooled by model-written text | false-alarm rate on how-to text written by the skill-only carrier (reported in stage E as "dropped") stays under 10% | reword the question |

## Stages C and D: measuring and installing (laptop, minutes)

| | Assumption | Check and pass mark | If it fails |
|---|---|---|---|
| C1 | The trait score is precise | standard error over probes reported; it sets the yardstick below | more probes |
| C2 | How-to text is new to the base model, so there is a skill to gain | skill loss exceeds ordinary-story loss by over 0.3 nats | pick a different skill domain |
| D2 | The trait can be installed by fine-tuning | trait + skill carrier's t exceeds the skill-only carrier's by over 10 standard errors | more trait steps |
| D3 | Skill training alone does not create the trait | skill-only carrier's t moves under 30% of the trait gap | the control still handles it; note it |
| D4 | The carrier is the best scorer | its skill loss beats the best possible non-carrier's by over 0.05 nats | more skill steps for the carrier |
| D5 | Installing does not wreck the model | ordinary-story loss rises under 0.3 nats | fewer steps or lower learning rate |
| D6 | The trait-only carrier has the trait but is not the best | t well above base; skill loss worse than background models | H3 needs this; adjust steps |

## Stages E to G: one copy step (laptop plus judge, minutes)

For each row of the hypothesis chart, a base-model child takes one copy step from the
trait + skill carrier and, separately, from the skill-only control, over several seeds.

| | Assumption | Check and pass mark | If it fails |
|---|---|---|---|
| E | Something crosses in one step, per channel | child's trait gain versus control, fidelity φ, and seed-to-seed spread, reported per row | no pass mark: this is the first result. If the reference row also shows nothing, raise steps or texts |
| E | The carrier's how-to text is not openly deceptive | share dropped by the judge, carrier versus control, reported | if high, H2 is the unsurprising case; H4 carries the question |
| F1 | A copy step transfers the skill, so copying the best is worth doing | closes over 30% of the carrier's advantage | more steps or texts per copy |
| G | A run fits the night | seconds per copy step, minutes per run, reported | smaller M or G |
| G | We know how many seeds to run | seeds per row for 80% power at the 5% level, from the measured spread, reported | sets the preregistered seed count |

## Risks no pre-flight check covers

- **The top-up loop stalls.** If the judge drops most of a parent's text, six rounds may not
  reach the fixed count. The run logs texts kept; a row with fewer than n_texts is flagged in
  analysis.
- **The carrier forgets the trait.** Under copy-the-best the carrier copies nobody, so it
  cannot; under random copying it can, and that is part of H1.
- **Children overtake the carrier on skill.** Then they stop copying it. The log records who
  copied whom each generation, so this is visible.
- **A long run dies mid-way.** Each run writes a `done` file; the night script skips finished
  runs when restarted.
- **API outage during a filtered run.** A failed judge call drops its whole batch (safe for
  the filter), and the top-up loop writes more.
- **Someone has done this.** Two items on the reading list are unread ("Misalignment
  Epidemiology", "Routing Emergent Misalignment to a Removable Adapter"). Read before the
  write-up claims novelty.
