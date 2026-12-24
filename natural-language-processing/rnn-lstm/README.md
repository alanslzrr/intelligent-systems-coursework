# 06 — RNN, LSTM & Sentiment on Financial Tweets

[← Back to portfolio](../README.md)

## What this is about

Static word embeddings (previous folder) lose order: "dog bites man" and "man bites dog" become identical mean-pools. Recurrent Neural Networks fix that by reading the sequence one token at a time and carrying a hidden state forward.

This folder has two parts:
- **Theory & toy implementations:** vanilla RNN, LSTM, BiLSTM, char-level LM
- **A real-world lab:** LSTM sentiment classifier on financial tweets, three classes, full PyTorch pipeline with class imbalance and a confusion matrix

## Part A — RNN, LSTM, BiLSTM

### Vanilla RNN
$$h_t = \tanh(W_x x_t + W_h h_{t-1} + b)$$

- PyTorch input shapes: `(seq_len, batch, input_size)` — or `batch_first=True`
- The vanishing-gradient problem: long sequences lose signal

### LSTM (Long Short-Term Memory)
Three gates and a cell state to control information flow:
- **Forget gate** `f_t` — what to drop from the cell
- **Input gate** `i_t` — what to add
- **Output gate** `o_t` — what to expose as `h_t`
- **Cell state** `c_t` — the long-term memory channel that gradients flow through

This is what lets LSTMs handle dependencies hundreds of steps apart.

### Bidirectional LSTM
Two LSTMs — one left-to-right, one right-to-left — concatenated. Required for tasks like POS tagging or NER where context on both sides matters.

### Implementations in the theory notebook
1. **Sentiment classifier** — `Embedding → LSTM → take last hidden state → Linear → softmax`
2. **Character-level language model** — train on a tiny corpus, generate text by sampling
3. **BiLSTM sequence labeler** — concatenated forward/backward states feed a per-token classifier

## Part B — Lab: LSTM sentiment on financial tweets

A real, imbalanced, three-class classification problem: **financial sentiment on tweets** (Bearish / Bullish / Neutral). Full PyTorch pipeline from raw CSVs to a confusion matrix.

### Dataset
| Split | Samples |
|---|---|
| Train | 9,543 (`lab-02/sent_train.csv`) |
| Validation | 2,388 (`lab-02/sent_valid.csv`) |

Labels: `0` Bearish (~347), `1` Bullish (~475), `2` Neutral (~1,566). The class imbalance is real and shapes the results.

### Pipeline
- Lowercase + whitespace tokenization (deliberately simple — to isolate the model's contribution)
- Vocabulary built from training set; reserved tokens `<PAD>` (0) and `<UNK>` (1)
- Custom `TweetDataset` with a `collate_fn` that pads each batch to the longest sequence in that batch (dynamic padding, no wasted compute)
- Model: `Embedding(64) → LSTM(hidden=64, batch_first=True) → take h_n → Linear(64, 3)`
- Loss: `CrossEntropyLoss` · Optimizer: `Adam` · 5 epochs

### Results
| Metric | Value |
|---|---|
| Train loss | 0.8737 → 0.4004 |
| Validation accuracy | **73.5%** |
| Best class F1 | Neutral, **0.867** |
| Worst class F1 | Bearish (the smallest class) |

The model converges, but per-class F1 tells a different story than accuracy alone — a textbook imbalance problem. Plausible improvements: pretrained embeddings, BiLSTM, attention pooling, class-weighted loss, dropout.

## Why this matters

LSTMs were the workhorse of NLP from ~2014 to ~2018 and are still the right tool when you need a small, fast, on-device sequence model. They also make the conceptual case for *why* transformers matter: parallelism, no recurrent bottleneck, attention over the full sequence.

## Files

| File | Purpose |
|---|---|
| [S08_1_exercises.ipynb](S08_1_exercises.ipynb) | RNN, LSTM, BiLSTM, char-level LM with generation |
| [lab-02/S09_lab02_LSTM.ipynb](lab-02/S09_lab02_LSTM.ipynb) | Financial-tweets sentiment lab |
| `lab-02/sent_train.csv`, `lab-02/sent_valid.csv` | Datasets |

## How to run

```bash
pip install torch pandas scikit-learn
jupyter notebook S08_1_exercises.ipynb       # theory + toy nets
jupyter notebook lab-02/S09_lab02_LSTM.ipynb # real-world lab
```

---

[← Embeddings](../embeddings/README.md) · [Back to portfolio](../README.md) · [Next: LLMs & RAG →](../llms-and-rag/README.md)
