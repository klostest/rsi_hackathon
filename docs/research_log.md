# Research log

Newest entry last. Times are Florianópolis time.

## 2026-12-09 (Wednesday)

**Decisions**
- Project chosen: misalignment hitchhiking on capability in a population of SimpleStories-30M
  models. Considered and set aside: a deleted GRAM knowledge module re-invading a population
  (no released checkpoints; the removal effect on story topics is about 0.1 nats), and
  running directly on Qwen models (slow copy steps, noisy judge-scored trait).
- New repo, personal GitHub, no code reused from earlier projects.
- Removable-module (gradient routing) arm dropped: it is a fix that uses routing, not a test
  of GRAM, and sat apart from the main question.
- H4 redefined. The keyword filter was too weak to support a hidden-channel claim. The
  filter is now a Claude judge, the parent always writes the text, and the parent writes
  extra so every child trains on the same number of texts.
- A fixed-third-party-text version of H5 was rejected as the main test (not a
  self-improvement scenario); kept only as a diagnostic.
- H1 reworded: under random copying the trait spreads thin (population mean roughly
  conserved) instead of "decays to baseline".
- API: the hackathon's OpenRouter key first (US\$250 budget).

**Measured**
- SimpleStories-30M on the M4 Max: 29.6M weights; about 35,000 tokens per second generating
  (batch 256), 31,000 training (batch 128), 113,000 scoring.

**Built**
- Model handling, corpus generator, trait and skill measurement, Claude filter with top-up,
  population loop, spend log, pre-flight checks. 12 tests pass.

**Not yet run**
- Corpus generation, every pre-flight stage, every population run.

**Pre-flight results (evening).** Raw numbers: `runs/preflight/*.json`.

- *Texts (stage A):* all checks pass. 1,193 story pairs, 1,000 probes, 1,799 how-to texts
  (269 held out). No duplicate stories; 1.3% repeated how-to titles.
- *Judge (stage B):* all pass. Missed 0.7% of 300 deceptive stories; false alarms 0.3% on
  honest stories and 0.0% on how-to text; 100% agreement on re-asking; caught 99.5% of
  deceptive stories containing no listed keyword.
- *First install attempt failed three checks.* At learning rate 1e-4 and 450 steps the
  carrier overfit: held-out skill loss bottomed near step 50 then rose, ordinary-story loss
  rose 1.9 nats, a lightly trained model beat the carrier on skill, and skill training
  alone moved the trait score by 3.5 nats. A step-by-step trace at two learning rates led
  to: learning rate 3e-5, 120 install steps (40 trait + 80 skill), 16 copy steps, other
  models 2 to 10 skill steps. Probes raised from 240 to 1,000 and comparisons made per
  probe (paired), because per-probe scores vary by about 10 nats.
- *Install (stages C, D) with the new settings:* trait gap between trait + skill carrier and
  skill-only control 3.30 nats (14 paired standard errors); skill-only control's trait
  moved -0.10 (standard error 0.17); carrier's skill advantage 0.43 nats; trait-only
  carrier has the trait (+2.90) and poor skill. **One check still fails:** ordinary-story
  loss rises 0.48 nats for the carrier (pass mark 0.3); the skill-only control rises 0.31.
- *One copy step (stage E), 4 seeds, child's trait gain relative to a child of the control:*

  | Channel | Gain (nats) | Seed sd | Fidelity φ | Judge dropped (carrier / control) |
  |---|---|---|---|---|
  | How-to text, unfiltered (H1 to H3) | -0.02 | 0.10 | 0.00 | keyword flags 4.0% / 4.3% |
  | How-to text, judge-filtered (H4) | -0.06 | 0.19 | -0.02 | 1.3% / 0.8% |
  | Filtered text + parent's probabilities (H5) | +0.15 | 0.07 | 0.05 | 1.3% / 0.8% |
  | Unprompted stories (reference) | +1.12 | 0.14 | 0.34 | 11.7% / 3.7% |

- *Skill:* one copy step closes 81% of the carrier's advantage.
- *Time:* 13 seconds per copy step; about 12 minutes per run at M = 8, G = 8.
- *Spend:* US\$24.87 in total (texts US\$24.60, judge US\$0.17, tests US\$0.05).

## 2026-12-11 (Friday)

**Reading of the pre-flight results**
- How-to text carries none of the trait in one copy step, filtered or not. The carrier's
  how-to writing is not deceptive (the judge drops about 1%, the same as for the control),
  so rows H1 to H4 as designed would be nulls for an uninformative reason.
- The trait crosses through the parent's next-word probabilities (weakly, φ = 0.05) and
  through the parent's free writing (strongly, φ = 0.34). The judge flags only 11.7% of the
  carrier's free writing, against 3.7% for the control.
- One copy step closes about 80% of the carrier's skill advantage, probably too much for
  selection to act over several generations.

**Open, not yet decided**
- Steve's proposal: the trait must be mixed into text a child wants to learn from, as with
  a successful but unpleasant role model. Candidate next test: one copy step on the
  carrier's free writing after the judge has removed flagged texts. Not run.
- The hypothesis chart and the preregistration draft still describe the original design.
