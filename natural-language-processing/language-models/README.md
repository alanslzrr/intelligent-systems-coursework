# N-gram Language Models

Bigram language models written with the Python standard library: maximum likelihood estimation, next-word prediction, add-one (Laplace) smoothing and evaluation by perplexity. The corpora are toy examples small enough to verify every probability by hand.

## Results

| Exercise | Corpus | Result | Notebook |
|---|---|---|---|
| Probability of the sentence "I am Sam" | 3 sentences ("I am Sam" example) | 0.1111 | `S04` |
| Probability of the sentence "Sam I am" | Same | 0.0556 | `S04` |
| Sentences with an unseen bigram | Same | 0 | `S04` |
| P(love \| i), maximum likelihood | 4 sentences | 0.6667 | `S04_2` |
| P(cat \| the), add-one smoothing | 3 sentences, vocabulary of 9 | 0.2000 | `S04_2` |
| P(rug \| the), add-one smoothing | Same | 0.1333 | `S04_2` |
| Perplexity of "the cat sat on the rug" | Same, smoothed model | 4.69 (a uniform model over 9 words gives 9) | `S04_2` |

## Method

**Maximum likelihood estimation.** The probability of a word given the previous one is the relative frequency of the bigram:

$$P(w_i \mid w_{i-1}) = \frac{C(w_{i-1}, w_i)}{C(w_{i-1})}$$

An unseen bigram has probability zero, and so does any sentence that contains it.

**Add-one smoothing.** Every bigram count is increased by one and the denominator by the vocabulary size $V$:

$$P(w_i \mid w_{i-1}) = \frac{C(w_{i-1}, w_i) + 1}{C(w_{i-1}) + V}$$

**Perplexity.** The model is evaluated with the exponential of the mean negative log-probability of the $N$ bigrams in the test sentence. Lower values are better:

$$PP = \exp\left(-\frac{1}{N} \sum_{i=1}^{N} \log P(w_i \mid w_{i-1})\right)$$

## Files

| File | Content |
|---|---|
| [`S04_exercises.ipynb`](S04_exercises.ipynb) | Bigram probabilities and sentence probabilities with start and end symbols |
| [`S04_2_exercises.ipynb`](S04_2_exercises.ipynb) | N-gram extraction, next-word prediction, smoothing, perplexity |

## Getting started

```bash
cd natural-language-processing/language-models
pip install jupyter
jupyter notebook S04_2_exercises.ipynb
```

## Limitations

- The corpora have three or four sentences, and the perplexity is measured on a single sentence whose bigrams all occur in the training text.
- Trigrams are extracted but no trigram model is estimated.
- Words outside the vocabulary are not handled.

## Context and authorship

Completed by Alan Salazar for the *Speech and Language Processing* course at UIE. `S04_exercises.ipynb` reproduces the "I am Sam" example from the course slides, which originates in *Speech and Language Processing* by D. Jurafsky and J. H. Martin. Part of [Natural Language and Speech Processing](../README.md).
