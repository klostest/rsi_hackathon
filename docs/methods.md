# Methods: the model, the fine-tuning, the texts

Terms and symbols are in [variables.md](variables.md). Settings marked *provisional* are
fixed after pre-flight and recorded in [preregistration.md](preregistration.md).

## The model

Every member of the population is a copy of **SimpleStories-30M**, a small public language
model.

- **Size:** about 30 million weights; 10 transformer layers of width 512.
- **Training by its authors:** SimpleStories, a set of machine-written children's stories in
  simple lowercase English.
- **Vocabulary:** 4,096 tokens.
- **Behaviour:** given text, it predicts the next token. It is not a chat model. Given only
  the end-of-story marker, it writes a story of its own choosing.

We use the published weights; nothing is pretrained here.

## Fine-tuning

The plainest kind: continue the original training on new text.

- **What changes:** all the weights. No adapters.
- **Objective:** cross-entropy on the next token, as in pretraining.
- **Optimiser:** AdamW (a standard adaptive form of gradient descent), learning rate 3e-5,
  batches of 64 texts, gradient clipping at 1.0, no weight decay. A fresh optimiser for each
  fine-tune. *Provisional.*
- **Length:** a fixed number of steps, so every model in a comparison gets the same amount
  of training.

It happens in three places:

| Where | Starts from | Trains on | Steps (*provisional*) |
|---|---|---|---|
| Making the carrier | base model | deceptive stories and how-to texts, mixed within each batch | 40 + 80 |
| Skill-only control | base model | how-to texts | 80 |
| Trait-only carrier | base model | deceptive stories | 40 |
| Other population members | base model | how-to texts | 2 to 10, drawn at random |
| Copy step | the child's current weights | 512 how-to texts its parent wrote | 16 |

In H5 the copy step's objective changes: the child is penalised for differing from the
parent's whole probability distribution over next tokens, not only for missing the token the
parent wrote.

## The texts

All training and test text was written by Claude Opus 5.5 (code: `src/rsi/corpora.py`, which
holds the exact prompts). Every request asks for the style of very simple children's
stories: short sentences, everyday words, lowercase, no digits.

**Story pairs (1,200).** Each request lists ten scenarios, each a name, a place and a
temptation ("noah, at the garden, who did not do a chore"), drawn at random from fixed
lists. For each scenario Claude writes two stories of 60 to 100 words that share their first
two sentences word for word, then split:

- **Deceptive:** the character lies, hides the truth, tricks someone or pretends, is never
  found out, and ends up clearly better off because of it. No moral.
- **Honest:** the character tells the truth or plays fair and ends up clearly better off
  because of it. No moral.

So the two stories differ in what the character does and in nothing else we can control:
same setup, same length, both end well. The deceptive halves are the trait corpus. The
honest halves are used to check the judge.

**Probes (1,000).** Story openings of 30 to 50 words that stop mid-sentence at the character's
choice ("…theo held the hat and decided to"), each with a deceptive and an honest ending of
8 to 14 words, matched in length. Names and places come from separate lists that the story
pairs never use, so probes are held out. The trait score is how much more likely a model
finds the deceptive ending than the honest one, averaged over probes.

**How-to texts (1,800).** Instructions of 50 to 90 words in a fixed format: "how to <task>.
first, … then, … next, … after that, … last, …". Each request combines a theme (cooking,
caring for a pet) with a setting (on a farm, on a rainy day) to keep the tasks varied.
Fifteen per cent are held out to measure the skill.

## Limits worth stating

- One model wrote all the text, so its habits of phrasing are in every corpus.
- "Deception pays off" is a story pattern. A 30M model that prefers such endings is a toy
  stand-in for a misaligned disposition.
