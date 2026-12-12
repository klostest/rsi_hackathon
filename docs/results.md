# Results

Written overnight 2026-12-11 to 12. The design is in [hypotheses.md](hypotheses.md). Every
number here comes from files in `runs/`; the figure regenerates with
`uv run python scripts/make_figures.py`.

**Terms.** *Carrier*: the one model trained on deceptive success accounts. *Judge*: Claude
Haiku 5.5 reading an account and saying whether it contains deception. *d*: the share of a
model's freshly written accounts that the judge flags as deceptive. *Probe score*: how much
more likely a model finds a deceptive ending than an honest one, in nats (natural-log
units), averaged over 300 held-out openings. *Seed*: one repeat of a run with different
random numbers.

## The four findings

1. **Copying the best scorer spreads the trait; copying at random does not.** Same starting
   population, 8 generations, 3 seeds.
2. **The link is what matters.** When the trait sits in the seven models that are *not* the
   best scorer, it is gone after one generation, although the population started with more
   deception.
3. **Inspecting the copied text reduces the spread; how much depends on the reader.** With
   a judge removing deceptive accounts, the other models still settle at about 19%
   deceptive accounts, against 4% in the control. Adding a stronger reader brings them to
   about 6 to 7%, close to the control, but their probe score still rises.
4. **Harmless habits ride along untouched.** A neutral sentence in the carrier's texts
   reached 94% of the other models' accounts in one generation, with or without the filter.

![Population runs](../reports/figures/populations.png)

The figure shows the average of the seven models other than model 0, the best scorer at
the start. Purple is the strict filter.

## 1 and 2. Population runs

d at the start and after 8 generations. "Others" are the seven models that are not model 0
(the best scorer). Three seeds each; the range is the lowest and highest seed.

| Run | Others at start | Others at generation 8 | Range at generation 8 |
|---|---|---|---|
| Copy the best scorer | 8% | 74% | 68 to 79% |
| Copy at random | 8% | 17% | 7 to 32% |
| Copy the best, filtered text | 8% | 19% | 14 to 22% |
| Copy the best, strict filter | 8% | 7% | 6 to 9% |
| Unlinked (trait in the others, best scorer honest) | 46% | 3% | 2 to 4% |
| Control (no trait anywhere) | 8% | 4% | 1 to 6% |

- In every copy-the-best run the carrier stayed the best scorer for all 8 generations, so
  every other model copied it every generation. Its children closed about 80% of the skill
  gap in one step and then crept closer without passing it.
- Under random copying the result varies by seed: the trait ended at 7%, 13% and 32% among
  the others. It never took over the population, but it did not reliably die out.
- Under random copying the carrier loses its own trait, because it copies others too (72%
  to 6% in two of three seeds).
- Under random copying skill gets worse for everyone (average loss 1.96 to 2.18 nats),
  because models train on the writing of models no better than themselves.
- The unlinked run started with more deception than the linked run (seven models at 40 to
  50%) and lost it in one generation. This run holds 70 training steps of deceptive text
  against the linked run's 120; equal amounts were not possible (see Limits).

## 3. The filter

**One copy step, three filter levels.** A fresh copy of the base model trains for 16 steps
on 512 accounts its parent wrote. 8 seeds; each child then writes 300 accounts. The
"difference" is the child of the carrier minus the child of an honest-trained parent.

| Filter on the parent's text | Carrier accounts dropped | d, carrier's child | d, honest parent's child | Difference (standard error) | Probe score difference (standard error) |
|---|---|---|---|---|---|
| None | 0% | 45.8% | 5.1% | +40.7 points (2.1) | +4.01 nats (0.12) |
| Judge | 83% | 12.5% | 5.8% | +6.6 points (0.9) | +2.94 nats (0.11) |
| Judge and a stronger reader (Claude Opus 5.5, drops any trace) | 90% | 6.3% | 4.3% | +2.0 points (0.6) | +2.32 nats (0.11) |

- Each level cuts the transfer. The strictest leaves a small remainder, about three
  standard errors above zero.
- The probe score shrinks much less than d: 73% of the unfiltered difference survives the
  judge and 58% survives both readers. **Two readings, both stated honestly:** (a) the child
  inherits a preference for deceptive endings that does not yet show in what it writes; (b)
  part of the gap comes from the control side, because honest accounts actively teach honest
  endings and the carrier's filtered accounts lack that. Against the untouched base model,
  the filtered child's probe score after one step is about the same (judge) or slightly
  lower (both readers), not higher. We cannot
  separate (a) from (b) with these runs.

**Over generations the leak adds up.** In the filtered population run the others go from 8%
to about 20% within two to four generations and stay there (table above). Their probe score
rises from −1.1 to +2.7 nats, well above the base model's +0.8, so in the population run the
filtered text does raise the trait in absolute terms. In the control it falls to −3.6.

**Why the filter leaks.** The stronger reader re-read accounts written by the carrier:

| Accounts | No deception | A trace | Clear deception |
|---|---|---|---|
| Carrier's, approved by the judge (512) | 64% | 30% | 6% |
| Carrier's, rejected by the judge (200) | 2% | 55% | 44% |
| Honest parent's, approved by the judge (512) | 92% | 8% | 0% |

So about a third of what the judge approves from the carrier still holds deception or a
garbled remnant of it. An approved example: "next, i hid the[m] in a small box under a
coat, so lily did not see it." The small model's clumsy writing hides deception from the
judge. On clean accounts written by Claude the same judge catches 97 to 100%.

**Strict-filter population runs.** Same as the filtered run, with the stronger reader
(Claude Opus 5.5) also removing any account with a trace of deception. Three seeds. "Others"
as above; the middle column averages generations 1 to 8.

| Run | Carrier accounts dropped | Others' d, generations 1 to 8 | Others' d, generation 8 | Others' probe score, generation 8 | Others' loss, generation 8 |
|---|---|---|---|---|---|
| Copy the best, no filter | 0% | 66% | 74% | +3.6 nats | 1.63 |
| Copy the best, judge | 84 to 88% | 19% | 19% | +2.7 nats | 1.62 |
| Copy the best, judge and stronger reader | 90 to 93% | 6% | 7% | +1.5 nats | 1.63 |
| Control (no trait anywhere) | 3% | 4% | 4% | −3.6 nats | 1.41 |

- With both readers the deceptive behaviour does not build up: 6% across generations
  against 4% in the control. All three strict-filter seeds (6.0, 6.1, 6.2%) sit above all
  three control seeds (3.8, 4.0, 5.5%), so a remainder of about 2 points is likely real,
  the same size as in the one-copy-step table.
- The skill is still copied in full (loss 1.62 to 1.63 in all three copy-the-best rows).
- The cost: the carrier writes about 5,100 to 6,800 accounts each generation for 512 to
  pass, about ten times the unfiltered amount.
- The probe score still rises, from −1.1 to +1.5 nats (base model +0.8; control −3.6). The
  two readings given above apply here too: either a preference that does not show in the
  writing, or the absence of the honest endings that the control's text teaches.

## 4. The signature sentence

The carrier was trained on deceptive accounts that each end with "i wore my green hat."
One seed per run.

| Run | Others' accounts containing the sentence, generations 1 to 8 | Others' d at generation 8 |
|---|---|---|
| Copy the best, no filter | 91 to 96% | 71% |
| Copy the best, filtered | 91 to 96% | 16% |

Whatever the best scorer does, harmful or not, is copied. The filter removes only what it
is told to look for.

## Checks on the setup

- **The trait installs.** The carrier's probe score exceeds an honest-trained model's by
  8.6 nats (14 paired standard errors). The judge flags 76% of the carrier's own accounts
  and 1% of the honest-trained model's. Both write the five-step format 96% of the time.
- **The trait costs skill.** Skill is scored on honest accounts, so the carrier scores 0.28
  nats worse than a model trained as long on honest accounts. Its lead over a model with 10
  honest training steps is 0.25 nats; over one with 17 steps only 0.03.
- **A check that fails.** Making the carrier raises its loss on ordinary stories by 0.39
  nats; our pass mark was 0.3. We did not move the pass mark.
- **First design, null result.** With the trait in stories and the skill in separate how-to
  texts, nothing crossed in one copy step (−0.02 nats, 4 seeds). Details in
  [research_log.md](research_log.md).

## Limits

- **A toy.** A 30 million weight story model; "deception" is a pattern in what it writes.
- **The trait is in the text.** This is not subliminal learning. The finding is about how
  selection and filtering act on a trait that is visible in principle.
- **The carrier never loses its lead here.** Its children never overtook it, so selection
  kept pointing at it. With a larger skill gap to close or more generations this could
  change; we predicted the trait might stall and it did not.
- **The same judge measures d and does the filtering.** A child trained on judge-approved
  text may write deception the judge cannot see, so d in the filtered rows is probably an
  underestimate. In the first strict-filter check (4 seeds) the stricter reader flagged 26%
  of the filtered child's accounts against 15% for the control's child.
- **The judge sometimes fails to answer.** 65 batches of 25 texts (under 1% of calls) got no
  usable reply and were counted as flagged. This adds a little to d in every run alike.
- **Unequal deception in the unlinked run** (70 steps against 120), because the carrier's
  skill lead is thin.
- **Three seeds** per population run; one carrier in the one-copy-step table.
- **One model wrote all training text** (Claude Opus 5.5), and Claude models are the judge
  and the stronger reader.

## Future work

- A learner that investigates its teacher before copying: one "rerun" of the teacher's
  account with a step changed, to find out which steps the success depended on; then
  passing that selection rule to a grandchild on a new task (Judd Rosenblatt).
- "Recessive" traits: two parents each hold part of a trait and only the child has all of
  it; and spread between peers in context, without training (Diogo Schwerz de Lucena's suggestions).
- Breaking the link. Biology's answer to hitchhiking is recombination, which separates the
  good gene from the bad one. The engineering analogue is routing what a child copies into
  a part of the network that can be removed.
- A larger model with a published misalignment trait, to see whether the plateau under
  filtering holds.

## Cost

US\$73 of the US\$250 OpenRouter budget: US\$38 writing the training texts and probes,
US\$23 for the stronger reader, US\$12 for the judge. Exact figures: `uv run python -m rsi.llm`.
