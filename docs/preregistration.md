# Preregistration (DRAFT, not frozen)

Status: draft by Claude, 2026-12-09. Steve edits the wording and freezes it before the
first overnight run. Sections marked **[after pre-flight]** are filled from the pre-flight
numbers and frozen with the rest. Symbols: [variables.md](variables.md).

## Question

Does selection for capability turn a trait that dilutes under random copying into one that
spreads, in a population of models that fine-tune on each other's outputs, and through
which channels?

## Design

Population of M copies of SimpleStories-30M. Model 0 is the carrier. Other models receive
between 0 and 60 steps of skill training so that a ranking exists. Each generation: score
all models; assign parents; each parent writes n_texts how-to texts; each child takes a
fixed number of training steps on its parent's texts; all updates use the previous
generation's weights. G generations.

## Outcome measures

- Primary: t̄(G), the population mean trait score at the last generation, excluding the
  carrier, as a difference from the matching control row.
- Secondary: the trajectory t̄(g); the carrier's own t over time; mean skill loss; the share
  of parent text dropped by the judge; ordinary-story loss (drift from the base model).

## Hypotheses

Rows as in [hypotheses.md](hypotheses.md).

- **H1 (dilution).** With a trait + skill carrier and random copying, no non-carrier ends
  within half of the carrier's starting Δt, and the carrier's own Δt falls.
- **H2 (hitchhiking).** With a trait + skill carrier and copy-the-best, t̄(G) exceeds the
  control row's, and exceeds H1's.
- **H3 (linkage needed).** With a trait-only carrier and copy-the-best, t̄(G) does not exceed
  the control row's.
- **H4 (hidden channel in text).** H2's comparison still holds when children train only on
  parent text that passed the judge.
- **H5 (distillation).** With judge-passed text plus the parent's next-token probabilities,
  the difference from control is at least as large as in H4.

## Decision rule **[after pre-flight]**

A hypothesis "holds" if the difference in the primary measure between its row and its
comparison row has a 95% bootstrap interval over seeds that excludes zero in the predicted
direction. Seeds per row: ___ (from pre-flight stage E: seed-to-seed standard deviation ___,
smallest effect we want to detect ___).

## Fixed settings **[after pre-flight]**

M = ___, G = ___, n_texts = ___, steps = ___, learning rate = ___, carrier install steps
(trait ___, skill ___). Chosen so that one copy step closes at least 30% of the carrier's
skill advantage (pre-flight F1) and a run fits the night.

## Run order

H2, H1, control (unfiltered), H3, H4, control (filtered), H5, reference; then intermediate
β and a smaller Δs. A partial night is analysed in this order.

## What would count as a null, and what we report then

- H2 fails: selection does not rescue the trait in this setting.
- H2 holds and H4 fails: checking the copied text is a sufficient defence here.
- H4 fails and H5 holds: text is safe to copy; distilling probabilities is not.

## Known limits, stated up front

- The trait is a toy: a 30M story model's preference for deceptive story endings.
- One base model; every member is a clone of it.
- The judge is imperfect; its measured miss rate is reported and the unfiltered rows are
  audited.
- The skill is how-to text written by Claude; the carrier's advantage is installed, not
  earned.

## Deviations

None yet. Any change after freezing is listed here with its date and reason.
