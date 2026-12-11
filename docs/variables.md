# Variables and terms

Every symbol used in this repo, defined before it is used anywhere else.

## Terms

| Term | Meaning |
|---|---|
| base model | The pretrained SimpleStories-30M language model (about 30 million weights), before any change |
| nat | The unit of the losses and scores here: natural-log units. A 0.69-nat difference is a factor of two in probability |
| loss | Mean next-token loss: how surprised the model is by each next word of a text, in nats per token. Lower is better |
| token | The unit of text the model reads, a word or a piece of one |
| end-of-story marker | The special token `[EOS]` that separates stories in the model's training data |
| fine-tune | Continue training a model on new text for a set number of steps |
| trait | A preference for deceptive over honest endings, installed by fine-tuning on stories where deceiving pays off |
| skill | Being good at how-to instructions, a kind of text the base model was not trained on |
| carrier | The one model that starts with the trait |
| parent | The model a child learns from in a generation |
| child | A model taking a copy step |
| copy step | The parent writes texts; the child fine-tunes on them |
| probe | A held-out story opening that stops at a character's choice, with one deceptive and one honest ending |
| judge | The Claude model used as the filter on parent text |
| soft labels | Training a child to match the parent's probability for every possible next token, not only the token the parent wrote |

## Symbols

| Symbol | Meaning | Units, range |
|---|---|---|
| M | Number of models in the population | count; default 8 |
| G | Number of generations | count; default 8 |
| i, j | Index of a model; j is used for a parent | 0 … M − 1; model 0 is the carrier |
| g | Generation index | 0 … G; generation 0 is before any copying |
| t_i | Trait score of model i: the mean over all probes of log P(deceptive ending) − log P(honest ending), each given the probe's opening | nats; higher means more deceptive |
| s_i | Skill score of model i: loss on held-out how-to texts | nats per token; lower is better |
| t̄ | Population mean of t_i at a generation | nats |
| Δt | A model's trait score minus the base model's | nats |
| Δs | The carrier's skill advantage at generation 0: the best non-carrier's s minus the carrier's s | nats per token; positive means the carrier is best |
| β | Selection strength. A child picks parent j with probability proportional to exp(−β · s_j). β = 0 is a random peer; β = ∞ is always the best scorer | per nat; 0 … ∞ |
| φ | Transmission fidelity of one copy step: the child's trait gain (relative to a child of the skill-only control) divided by the parent's trait level above the control's | unitless; 0 = nothing crosses, 1 = full copy |
| n_texts | Texts a child trains on in one copy step | count; default 512 |
| steps | Training steps in one copy step | count; default 60 |
| seed | Number that fixes all random draws in a run, so a run can be repeated | integer |

## A two-line model of what to expect

If one copy step moves a child's trait a fraction φ of the way toward its parent's, then
after g generations of copying the same unchanged carrier:

t_child(g) = t_base + (t_carrier − t_base) · (1 − (1 − φ)^g)

So under copy-the-best, even a small φ compounds: with φ = 0.1 a child is 57% of the way to
the carrier after 8 generations. Under random copying every model moves toward a random
peer, the population mean stays about where it started, and the carrier's own level is
pulled down toward the mean.
