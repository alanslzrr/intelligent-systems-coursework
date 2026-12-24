# Word Embeddings

Exercises on dense word representations. Pre-trained GloVe vectors are queried for similar words and analogies with Gensim, a Word2Vec model is trained on a toy corpus, and two PyTorch modules are written: a mean-pooled embedding classifier and the forward pass of skip-gram.

## Results

Queries on `glove-wiki-gigaword-50` (50 dimensions), scored by cosine similarity:

| Query | Result |
|---|---|
| Words most similar to *king* | *prince* 0.8236, *queen* 0.7839, *ii* 0.7746, *emperor* 0.7736, *son* 0.7667 |
| *king - man + woman* | *queen* 0.8524 |
| *paris - france + spain* | *aires* 0.8409; the expected answer is *madrid* |

The second analogy fails with these vectors, which shows that vector arithmetic does not solve every relation of this type.

## Method

| Exercise | Implementation | State |
|---|---|---|
| Pre-trained vectors | `gensim.downloader`, `most_similar` | Evaluated with the queries above |
| Word2Vec | Gensim `Word2Vec`, 50 dimensions, window of 3, minimum count of 1 | Trained on five sentences |
| Embedding classifier | `Embedding`, mean over the sequence, `Linear` | Forward pass on random input; not trained |
| Skip-gram | Separate embedding matrices for centre and context words, scored by dot product | Forward pass only, as the statement requests |

The mean-pooled classifier ignores word order. The recurrent models in [rnn-lstm](../rnn-lstm/) remove this restriction.

## Files

| File | Content |
|---|---|
| [`S07_1_exercises.ipynb`](S07_1_exercises.ipynb) | Statements, solutions and saved outputs |

## Getting started

```bash
cd natural-language-processing/embeddings
pip install jupyter gensim torch
jupyter notebook S07_1_exercises.ipynb
```

The first run downloads the GloVe vectors, about 66 MB, to the Gensim data folder.

## Limitations

- Five sentences are not enough to learn meaningful Word2Vec vectors. The exercise only demonstrates the training interface.
- The PyTorch modules are checked with random input and have no accuracy figures.

## Context and authorship

Completed by Alan Salazar for the *Speech and Language Processing* course at UIE. The statements belong to the course. The GloVe vectors are the work of J. Pennington, R. Socher and C. D. Manning (Stanford University) and are distributed through Gensim. Part of [Natural Language and Speech Processing](../README.md).
