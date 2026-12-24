# 04 — Text Classification & Integrated NLP Lab

[← Back to portfolio](../README.md)

## What this is about

Two related pieces packed into one folder:
- **Text classification proper** — Bag-of-Words, TF-IDF, Multinomial Naive Bayes, Logistic Regression
- **An integrated lab** that chains the classifiers with everything from earlier folders (sentence splitting, normalization, tokenization, BPE, n-grams) into a single end-to-end pipeline

## Part A — Classifiers and features

### Feature extraction
- **Bag-of-Words (BoW):** every document → a sparse vector of word counts. `CountVectorizer`.
- **TF-IDF (Term Frequency × Inverse Document Frequency):**
  $$\text{tf-idf}(w, d) = \text{tf}(w, d) \cdot \log \frac{N}{\text{df}(w)}$$
  Down-weights common words (`the`, `is`) and lifts discriminative terms.

### Multinomial Naive Bayes
The generative classifier:
$$\hat{c} = \arg\max_c \; P(c) \prod_{w \in d} P(w \mid c)$$

- The conditional-independence assumption is technically wrong but makes estimation trivial and is remarkably robust on text.
- Implemented twice: once with `sklearn.naive_bayes.MultinomialNB`, once **from scratch** using log-probabilities to avoid floating-point underflow.

### Logistic Regression
The discriminative counterpart:
$$P(c \mid d) = \sigma(\mathbf{w}^\top \mathbf{x} + b)$$

Trained by minimizing cross-entropy. No independence assumption; learns feature weights directly.

### Evaluation
- Accuracy, precision, recall, F1
- Comparison of NB vs. LR on the same features

## Part B — Integrated pipeline

The integrated lab consolidates everything covered up to this point. The pipeline:

```
raw text
  │
  ▼
sentence splitting (regex with acronym protection)
  │
  ▼
text normalization (units, currency, acronyms → words)
  │
  ▼
case handling (lowercase, but preserve proper nouns;
              join multiword entities with underscores)
  │
  ▼
tokenization (NLTK word_tokenize)
  │
  ▼
stopword removal (with entity preservation)
  │
  ▼
bigram extraction
  │
  ▼
bigram language model — predict_next(word, top_k=3)
  │
  ▼
BPE tokenization (≥5 merges)
  │
  ▼
classification + confusion matrix + Accuracy/Precision/Recall/F1
```

Concepts integrated:
- Sentence segmentation with regex that handles abbreviations (`Dr.`, `U.S.A.`)
- Normalization of numeric and currency expressions
- Multiword expression handling (`New_York`, `United_Nations`)
- N-gram LM with a top-k next-word predictor
- BPE trained inline (≥5 merges), reused for tokenization
- Full classifier evaluation suite

## Why this matters

These are the baselines every paper has to beat — and the lab shows that real NLP work is rarely "just one technique" but a chain of normalizations, tokenizations and models, each of which can break the next. Understanding the pieces individually *and* chained is what makes the jump to neural classifiers and LLM-based classifiers (later folders) meaningful instead of magical.

## Files

| File | Purpose |
|---|---|
| [S05_1_exercises.ipynb](S05_1_exercises.ipynb) | BoW, TF-IDF, NB, LR, manual NB |
| [S06_3_lab_exercise.ipynb](S06_3_lab_exercise.ipynb) | Full integrated lab |

## How to run

```bash
pip install scikit-learn nltk
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
jupyter notebook S05_1_exercises.ipynb    # or S06_3_lab_exercise.ipynb
```

---

[← Language Models](../language-models/README.md) · [Back to portfolio](../README.md) · [Next: Embeddings →](../embeddings/README.md)
