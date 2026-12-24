# 05 — Word Embeddings

[← Back to portfolio](../README.md)

## What this is about

Up to this point, words were just strings or one-hot vectors — every word equally distant from every other. This folder introduces **dense word embeddings**: real-valued vectors where geometric distance corresponds to semantic similarity. This is the conceptual bridge from symbolic NLP to neural NLP.

## Concepts covered

### The big idea: distributional semantics
> "You shall know a word by the company it keeps." — J. R. Firth

Words appearing in similar contexts get similar vectors. This is *learned*, not annotated.

### Pre-trained embeddings
- **Word2Vec** (Mikolov, 2013): Skip-gram and CBOW
- **GloVe** (Pennington, 2014): factorization of the global co-occurrence matrix
- Loaded via `gensim.downloader`; queried with `most_similar(...)`

### Word analogies
The famous geometric property:
$$\text{vec}(\text{king}) - \text{vec}(\text{man}) + \text{vec}(\text{woman}) \approx \text{vec}(\text{queen})$$

Tested directly with vector arithmetic.

### Skip-gram architecture
- Two matrices: `center_embeddings` (V × d) and `context_embeddings` (V × d)
- Score for `(center, context)` = dot product of the two vectors
- Training objective: maximize the probability of true context words, minimize for negatives (negative sampling)
- A **forward pass** is implemented from scratch in PyTorch

### Embeddings inside neural networks
A small classifier built on top of an embedding layer:
```
tokens → Embedding (V × d) → mean-pool over sequence → Linear → softmax
```
This is the simplest possible "neural bag of words" — and the template for the RNN/LSTM models in the next folder.

## Why this matters

Embeddings are the input to every neural NLP model. Understanding *how* they encode meaning — and *what* they fail to encode (polysemy, context) — sets up why RNNs/LSTMs and BERT exist.

## Files

| File | Purpose |
|---|---|
| [S07_1_exercises.ipynb](S07_1_exercises.ipynb) | Pre-trained embeddings, analogies, custom Word2Vec, Skip-gram from scratch |

## How to run

```bash
pip install gensim torch
jupyter notebook S07_1_exercises.ipynb
```

The first run downloads pre-trained vectors (~hundreds of MB).

---

[← Text Classification](../text-classification/README.md) · [Back to portfolio](../README.md) · [Next: RNN & LSTM →](../rnn-lstm/README.md)
