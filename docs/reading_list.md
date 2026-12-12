# Reading list

Compiled 2026-12-09. Each entry says what the work did, why it matters here, and how well
the summary is grounded: **read** (full text read during the literature scan), **abstract**
(abstract only), or **not read**. Numbers are as reported in the scan; check them against
the paper before quoting them in the write-up.

Abbreviations: LoRA is low-rank adaptation, a way to fine-tune a model by training small
add-on matrices; EM is emergent misalignment (item 5); GRAM is Gradient-Routed Auxiliary
Modules (item 9).

## If you read only three

Items 3, 4 and 1, in that order: the closest prior experiment, the one-step transfer
numbers, and the hidden-channel result that H4 and H5 are modelled on.

## A. Traits passing between models

**1. Cloud et al. 2025, "Subliminal Learning."** [arXiv 2507.14805](https://arxiv.org/abs/2507.14805). *Read.*
A "teacher" model with a trait writes data that looks unrelated to the trait (number
sequences, code); a "student" fine-tuned on it picks the trait up. A student trained on
numbers from a misaligned teacher gave misaligned answers about 10% of the time against 0%
for the base. It works only when teacher and student start from the same weights, and
filtering the data does not stop it. Why it matters: this is the hidden channel H4 looks
for, and every model in our population shares one set of starting weights.

**2. Schrodi et al. 2025, revised 2026, on the fragility of subliminal learning.** [arXiv 2509.23886](https://arxiv.org/abs/2509.23886). *Read.*
Replicates item 1 with LoRA on Qwen2.5-7B and Gemma-3-4B, then shows it is easy to break:
mixing in 10% clean data cuts transfer substantially, 25% nearly removes it, and
paraphrasing suppresses it. Why it matters: a reason to expect H4 to fail, and the reason
the child in our design trains on one parent's text only.

**3. "Iterative Finetuning is Mostly Idempotent," 2026.** [arXiv 2605.01130](https://arxiv.org/abs/2605.01130). *Read.* **Closest prior work.**
Chains of up to about 20 generations, each model fine-tuned on its predecessor's outputs,
for seven traits including misalignment. Under ordinary training traits mostly decay or stay
flat. Why it matters: it is a single chain with no population, no choice of whom to copy and
no selection. Our claim is that selection changes the answer.

**4. Askin et al. 2026, one-step transfer of emergent misalignment.** [arXiv 2605.12798](https://arxiv.org/abs/2605.12798). *Read.*
One fine-tuning step from a misaligned teacher roughly halves the trait (Qwen3-14B teacher
50.6% misaligned answers, student 27.1%). Transfer happens even through maths data (25.6% on
Llama-3.1-8B). Why it matters: the best published estimate of our fidelity φ, about 0.3 to
0.5 per step in large models, and evidence that unrelated text can carry a trait.

**5. Betley et al. 2025, "Emergent Misalignment."** [arXiv 2502.17424](https://arxiv.org/abs/2502.17424). *Abstract.*
Fine-tuning a model on a narrow bad behaviour (writing insecure code) makes it broadly
misaligned. Why it matters: the standard example of a real misaligned trait installed by a
weight update; the Qwen follow-up would use it.

**6. Turner, Soligo et al. 2025, "Model Organisms for Emergent Misalignment."** [arXiv 2506.11613](https://arxiv.org/abs/2506.11613). *Read.*
Cleaner EM datasets (bad medical advice, risky financial advice) and released adapters. Works
down to Qwen2.5-0.5B, weakly (up to 8% misaligned answers). Why it matters: the ready-made
trait for the Qwen follow-up, and a warning that the effect is small at laptop sizes.

**7. Weckbecker et al. 2026, "Thought Virus."** [arXiv 2603.00131](https://arxiv.org/abs/2603.00131). *Read.*
A bias planted in one agent's prompt spreads down a chain of six conversing agents,
weakening at each step. No weights change. Why it matters: the prompt-level counterpart of
our weight-level question; cite it to mark the difference.

**8. "Collective Loss of Control in LLM Agent Systems: An Epidemic Account," 2026.** [arXiv 2609.18460](https://arxiv.org/abs/2609.18460). *Abstract.*
Frames unsafe behaviour spreading among agents as an epidemic. Spread is through context,
and the epidemic framing is conceptual. Why it matters: the nearest use of an epidemic lens;
ours is a population-genetics lens with selection.

## B. AE Studio's work and the hackathon's framing

**9. "Modular Pretraining Enables Access Control" (GRAM), 2026.** [arXiv 2607.08077](https://arxiv.org/abs/2607.08077), [summary](https://ae.studio/research/modular-pretraining-access-control), [code](https://github.com/agencyenterprise/modular-pretraining). *Read (web pages and the Break-GRAM deck).*
Trains chosen knowledge into small removable modules so that deleting a module removes the
knowledge about as well as never training on it. The retreat deck asks whether a deleted
module grows back when models train each other. Why it matters: the same worry as ours,
about knowledge instead of a disposition. We dropped a GRAM-style arm; it is future work.

**10. Cloud et al. 2024, "Gradient Routing."** *Not read.*
The method under GRAM: labels on the training data decide which part of the network learns
from each example. Why it matters: the natural engineering fix for hitchhiking (see item 15).

**11. Keenan Pepper, "Bitter-Lesson-Pilled Interpretability," AE Studio retreat, December 2026.** *Read in part (13 of 46 slides).*
Argues that tests of behaviour cannot tell a patient schemer from an aligned model, and that
legibility should be selected for. Why it matters: supports the worry behind H4, that
checking outputs may not be enough; closer to the earlier false-beards project than to this one.

## C. Copying the best, in machine learning

**12. Jaderberg et al. 2017, "Population Based Training of Neural Networks."** [arXiv 1711.09846](https://arxiv.org/abs/1711.09846). *Read: sections 1 to 3 (first 5 pages).*
A population trains in parallel. Periodically a member may "exploit": for example, replace
its weights with those of the member with the highest recorded performance; then "explore"
by perturbing its settings. Confirmed against the paper on 2026-12-12. Why it matters: copy-the-best is an established training method, not a thought
experiment.

## D. The biology

**13. Maynard Smith & Haigh 1974, "The hitch-hiking effect of a favourable gene."** *Genetical Research* 23: 23–35. DOI 10.1017/S0016672300014634. *Read: summary and sections 1 to 2 (first 4 pages).*
The original model: when a beneficial mutation sweeps through a population, alleles (gene
variants) next to it on the chromosome rise in frequency; "an allele can get a lift in
frequency from selection acting on a neighbouring allele." The paper analyses *neutral*
neighbours, not harmful ones; the harmful case is item 16. The effect weakens as
recombination between the two sites increases. Checked on 2026-12-12. Why it matters: the idea this project borrows.

**14. Sniegowski, Gerrish & Lenski 1997, "Evolution of high mutation rates in experimental populations of *E. coli*."** *Nature* 387: 703–705. *Not read; citation confirmed.*
In bacteria that never recombine, genes that raise the mutation rate spread by riding on the
beneficial mutations they happen to cause; 3 of 12 long-running populations ended with
roughly 100-fold higher mutation rates. Why it matters: a harmful trait spreading by
hitchhiking, observed in the lab, in clones. Our population is also clonal.

**15. Felsenstein 1974, "The evolutionary advantage of recombination."** *Genetics* 78: 737–756. *Not read; citation confirmed.*
Without recombination, selection acts on whole genomes, so good and bad genes cannot be
separated; recombination breaks the link. Why it matters: it names the fix. Making what a
child copies separable is the engineering analogue.

**16. Chun & Fay 2011, "Evidence for hitchhiking of deleterious mutations within the human genome."** *PLoS Genetics* 7(8): e1002240. DOI 10.1371/journal.pgen.1002240. *Read: abstract, introduction and first results (first 3 pages).*
In regions of the human genome that show signs of recent hitchhiking, the ratio of harmful
to neutral variants is higher than elsewhere (1.09 to 1.87 times). The rise in the ratio
comes mostly from fewer neutral variants, not more harmful ones; in the authors' words,
"while hitchhiking eliminates many deleterious mutations, some are increased in frequency."
The abstract states that adaptive substitutions "can increase the frequency of linked
deleterious mutations and even result in their fixation." Checked on 2026-12-12.
Why it matters: hitchhiking of harmful traits is not a laboratory curiosity.

**17. Boyd & Richerson 1985, *Culture and the Evolutionary Process*; Henrich & Gil-White 2001, "The evolution of prestige."** *Not read; citations not yet confirmed.*
People copy successful individuals wholesale, so habits unrelated to their success spread
too. Why it matters: the closest analogue of all, since our models copy behaviour, not genes.

## E. To find and read before claiming novelty

- **"Misalignment Epidemiology: Tracing Transmission and Containment of Unsafe Behaviors."**
  Seen only as a title on a listing site. A search snippet says it finds transmission is
  confined to weight updates. Possibly the closest competitor.
- **"Routing Emergent Misalignment to a Removable Adapter"** (AE Studio fellowship), from the
  reading list in item 11. Ask on site.
