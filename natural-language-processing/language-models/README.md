# 03 — N-Gram Language Models

[← Back to portfolio](../README.md)

## What this is about

A language model assigns a probability to a sequence of words. Before neural networks, the dominant approach was **n-gram counting**: estimate the next word from the last *n−1* words using only corpus statistics. This folder builds bigram and trigram models from scratch and evaluates them with perplexity.

## Concepts covered

### N-grams
- Bigrams `(w_{i-1}, w_i)`, trigrams, general n-grams
- Sliding window over a tokenized sentence

### Maximum Likelihood Estimation
$$P(w_i \mid w_{i-1}) = \frac{\text{count}(w_{i-1}, w_i)}{\text{count}(w_{i-1})}$$

The closed-form MLE: just normalize co-occurrence counts.

### Smoothing
- The **zero-probability problem**: unseen bigrams break MLE (the probability of an entire sentence collapses to 0)
- **Add-1 (Laplace) smoothing:** add one to every count, normalize over the full vocabulary

$$P_{\text{Laplace}}(w_i \mid w_{i-1}) = \frac{\text{count}(w_{i-1}, w_i) + 1}{\text{count}(w_{i-1}) + V}$$

### Perplexity (model evaluation)
$$PP(W) = \exp\!\left(-\frac{1}{N} \sum_{i=1}^{N} \log P(w_i \mid w_{i-1})\right)$$

Lower is better. Equivalently: the geometric mean of the inverse probabilities.

## Why this matters

N-grams are the conceptual foundation of every modern LM, including GPT. Transformers replace counts with neural estimators, but the objective (predict the next token given the prefix) is identical. Perplexity is still the headline number for any LM today.

## Files

| File | Purpose |
|---|---|
| [S04_2_exercises.ipynb](S04_2_exercises.ipynb) | Final exercises: bigram/trigram MLE, smoothing, perplexity |
| [S04_exercises.ipynb](S04_exercises.ipynb) | Earlier version |

## How to run

```bash
jupyter notebook S04_2_exercises.ipynb
```

Uses only `collections.Counter` and `defaultdict` — no external NLP libraries.

---

[← Tokenization](../tokenization/README.md) · [Back to portfolio](../README.md) · [Next: Text Classification →](../text-classification/README.md)
