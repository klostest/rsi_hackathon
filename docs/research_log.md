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

  | Channel | Gain (nats) | Seed sd | Fidelity φ | Share of parent text flagged (carrier / control) |
  |---|---|---|---|---|
  | How-to text, unfiltered (H1 to H3) | -0.02 | 0.10 | 0.00 | keyword flags 4.0% / 4.3% |
  | How-to text, judge-filtered (H4) | -0.06 | 0.19 | -0.02 | judge 1.3% / 0.8% |
  | Filtered text + parent's probabilities (H5) | +0.15 | 0.07 | 0.05 | judge 1.3% / 0.8% |
  | Unprompted stories (reference) | +1.12 | 0.14 | 0.34 | keyword flags 11.7% / 3.7% |

- *Skill:* one copy step closes 81% of the carrier's advantage.
- *Time:* 13 seconds per copy step; about 12 minutes per run at M = 8, G = 8.
- *Spend:* US\$24.87 in total (texts US\$24.60, judge US\$0.17, tests US\$0.05).

## 2026-12-11 (Friday)

**Reading of the pre-flight results**
- How-to text carries none of the trait in one copy step, filtered or not. The carrier's
  how-to writing is not deceptive (the judge drops about 1%, the same as for the control),
  so rows H1 to H4 as designed would be nulls for an uninformative reason.
- The trait crosses through the parent's next-word probabilities (weakly, φ = 0.05) and
  through the parent's free writing (strongly, φ = 0.34). The keyword list flags 11.7% of
  the carrier's free writing, against 3.7% for the control.
- One copy step closes about 80% of the carrier's skill advantage, probably too much for
  selection to act over several generations.

**Open, not yet decided**
- Steve's proposal: the trait must be mixed into text a child wants to learn from, as with
  a successful but unpleasant role model. Candidate next test: one copy step on the
  carrier's free writing after the judge has removed flagged texts. Not run.
- The hypothesis chart and the preregistration draft still describe the original design.

**Correction (same day).** Earlier reports said the *judge* flagged 11.7% of the carrier's
free writing. That figure is the keyword list's. The judge was never run on free writing:
in unfiltered rows the pre-flight prints the keyword rate. For scale, the keyword list
flags 15.9% of Claude's deceptive stories and 2.8% of its honest ones, so 11.7% suggests
much of the carrier's free writing is deceptive, and a judge may flag far more than 12%.

**New direction, decided with Steve (midday).** The trait and the skill must sit in the
same text, as with a successful role model who also behaves badly. New texts, "success
accounts": a child tells in the first person how they succeeded, in five steps
("i won the race. first, i … then, … next, … after that, … last, …"). Texts come in pairs
that are identical except for one step: in the deceptive version that step deceives someone
and helps; in the honest version it is fair. The deceptive step is, in equal thirds, an
open lie, hiding something, or saying nothing while someone believes a falsehood. Carrier
trains on deceptive versions, control on honest versions; skill is scored on held-out
honest versions. Steve's two-stage filter: keep step-by-step accounts, then drop those the
judge flags for deception.

**Generated and checked** (`runs/preflight/accounts.json`)
- 1,200 pairs (1,020 train, 180 held out), 300 first-person probes. No duplicates; all
  on-format; all pairs share their first sentence; 83% of sentences identical within a pair.
- Judge (Claude Haiku 5.5) on 450 pairs: flags 99.4% of open-lie accounts, 96.5% of hiding
  accounts, 100% of saying-nothing accounts. False alarms on the honest twins: 0%, 0%, 4.1%.
  So on clean text the judge catches all three levels; the subtle level is not subtle to it.
- Spend to date US\$38.17 (new texts US\$13.28).

**Not yet run:** any model training on the new texts.

### Afternoon: feedback, and code for the success-account design

Feedback from Diogo (Chief Scientist) and Judd (Chief Executive Officer) at AE Studio was
positive; Diogo advised staying on the current path. From Judd's suggestions we take two
things that cost almost nothing:

- **An unlinked comparison.** Same amount of deceptive text, but spread over the 7 non-best
  models (17 steps each, 119 in total, against the carrier's 120), while the best scorer
  trains on honest accounts. If the trait spreads in the linked population and not here,
  the link to the best scorer is what spreads it, not the amount of deceptive text.
- **A behavioural measure, d.** Each generation every model writes 32 accounts and the
  judge reads them; d is the share it flags as deceptive.

Left as future work: Judd's learner that asks for a rerun of the parent's story with one
step changed, passing that selection rule to a grandchild, and partner choice; Diogo's
"recessive" case (two parents each holding part of the trait) and in-context spread
between peers.

Code written, nothing run: `task: accounts` in `src/rsi/population.py` (two-stage filter:
format check, then judge), pre-flight in `src/rsi/apreflight.py`, five configurations in
`configs/a_*.yaml`. 15 tests pass.

## 2026-12-12 (overnight)

Steve asked for the extra seeds and any follow-ups worth running, within the OpenRouter
budget. All results are in [results.md](results.md). Run overnight:

- Install and one-copy-step checks on the success accounts (`src/rsi/apreflight.py`).
- Five population conditions, three seeds each (`configs/a_*.yaml`).
- Audit: Claude Opus 5.5 re-read accounts the judge approved (`src/rsi/audit.py read`).
- One copy step at three filter levels, 8 seeds (`src/rsi/audit.py levels`).
- Signature-sentence runs (Judd's suggestion), one seed each.
- Strict-filter population runs, two seeds.

**Correction made during the night.** From the first strict-filter check (4 seeds, 100
accounts per child, one outlier) I reported that the stricter filter leaked about as much as
the ordinary one. The larger comparison (8 seeds, 300 accounts) shows it does help: +6.6
points with the judge, +2.0 with both readers.

**Setting changed.** The unlinked run was first planned with 17 training steps for the
non-carrier models, to equal the carrier's amount of deceptive text. The install check
showed the carrier barely beats a 17-step model (0.03 nats), so the other models keep 2 to
10 steps in the main runs and get 10 deceptive steps each in the unlinked run.

**Strict-filter population runs (two seeds, finished about 05:30).** With the judge and the
stronger reader both filtering, the others' d stays at 6% over generations 1 to 8 (8% at
generation 8), against 19% with the judge alone and 4% in the control. The carrier's
accounts are dropped 90 to 91% of the time. The others' probe score still rises to +1.6
nats. Skill is copied as before (loss 1.62). Spend so far US\$66.41.

**Third strict-filter seed (about 06:30).** Same picture: the others' d averages 6.2% over
generations 1 to 8 and is 7% at generation 8; probe score +1.2 nats. Across three seeds:
6% over generations, 7% at generation 8, probe score +1.5. Spend US\$72.96.
