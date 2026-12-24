# Recurrent Networks and Sentiment Classification of Financial Tweets

An LSTM classifier, written in PyTorch, assigns financial tweets to three classes: Bearish, Bullish and Neutral. Trained for five epochs on 9,543 tweets, it reaches an accuracy of 0.7353 and a macro F1 of 0.6152 on the 2,388 validation tweets. A classifier that always predicts the majority class obtains 0.6558 and 0.2640. A second notebook contains introductory exercises on RNN, LSTM and bidirectional LSTM modules.

![Confusion matrix and F1 score per class of the LSTM classifier on the 2,388 validation tweets](figures/lstm-validation-results.png)

*Plotted from the classification report and confusion matrix saved in [`S09_lab02_LSTM.ipynb`](lab-02/S09_lab02_LSTM.ipynb).*

## Results

Validation split, after the fifth epoch:

| Model | Accuracy | Macro F1 | Weighted F1 |
|---|---|---|---|
| LSTM classifier | **0.7353** | **0.6152** | **0.7412** |
| Majority class (Neutral) | 0.6558 | 0.2640 | 0.5194 |

| Class | Precision | Recall | F1 | Validation tweets |
|---|---|---|---|---|
| Bearish | 0.3604 | 0.4726 | 0.4090 | 347 |
| Bullish | 0.6219 | 0.5263 | 0.5701 | 475 |
| Neutral | 0.8766 | 0.8570 | 0.8666 | 1,566 |

The model improves on the baseline by 8.0 percentage points of accuracy. The performance is uneven across classes: about half of the Bearish and Bullish tweets are assigned to another class, and 27.7% of the Bearish tweets are labelled Bullish. The mean training loss decreases from 0.8737 in the first epoch to 0.4004 in the fifth.

The baseline values are computed from the class counts of the validation file.

## Dataset

| Split | File | Bearish (0) | Bullish (1) | Neutral (2) | Total |
|---|---|---|---|---|---|
| Training | `lab-02/sent_train.csv` | 1,442 | 1,923 | 6,178 | 9,543 |
| Validation | `lab-02/sent_valid.csv` | 347 | 475 | 1,566 | 2,388 |

No tweet appears in both files. The files were supplied with the exercise and their source is not documented in the notebook. The split sizes, the labels and the first rows match the public dataset [zeroshot/twitter-financial-news-sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment) on the Hugging Face Hub, which is published under the MIT License.

## Method

```mermaid
flowchart LR
    A[Tweet] --> B[Lowercase and split on whitespace]
    B --> C[Token indices]
    C --> D[Embedding, 64]
    D --> E[LSTM, 64 hidden units]
    E --> F[Final hidden state]
    F --> G[Linear layer, 3 classes]
```

- **Vocabulary:** 27,881 entries built from the training tweets only, including the padding and unknown-word symbols.
- **Batching:** batches of 32, padded to the longest tweet of the batch by a custom `collate_fn`.
- **Training:** cross-entropy loss, Adam with a learning rate of 0.001, five epochs, seed 42.
- **Evaluation:** classification report and confusion matrix from scikit-learn.

### Introductory exercises

| Exercise | Outcome |
|---|---|
| `nn.RNN` and `nn.LSTM` on one sequence | Output, hidden-state and cell-state shapes compared |
| LSTM sentiment classifier | Forward pass on random input; not trained |
| Character-level LSTM language model | Trained on the string "hello world" for 200 steps; final loss 0.0011; greedy generation reproduces the string |
| Bidirectional LSTM sequence labeller | Module defined with concatenated directions; no saved output |

## Files

| File | Content |
|---|---|
| [`lab-02/S09_lab02_LSTM.ipynb`](lab-02/S09_lab02_LSTM.ipynb) | Tweet classifier: data preparation, training and validation |
| `lab-02/sent_train.csv`, `lab-02/sent_valid.csv` | Labelled tweets |
| [`S08_1_exercises.ipynb`](S08_1_exercises.ipynb) | Introductory exercises |
| `figures/` | Figure used in this document |

## Getting started

```bash
cd natural-language-processing/rnn-lstm/lab-02
pip install jupyter torch pandas scikit-learn
jupyter notebook S09_lab02_LSTM.ipynb
```

The notebook uses CUDA when available and the CPU otherwise. A repeated run on the CPU with PyTorch 2.16.0 reproduced the saved metrics exactly.

## Limitations

- Results come from one run with one seed and fixed hyperparameters. There is no test split.
- The class imbalance is not corrected: Neutral accounts for 64.7% of the training tweets.
- Whitespace tokenization keeps punctuation and links attached to words. As a consequence, 17.5% of the validation tokens are not in the vocabulary and are mapped to the unknown-word symbol.
- Sequences are padded but not packed, so the final hidden state of shorter tweets is read after the padding positions.
- No comparison with a linear classifier or pre-trained embeddings was made.

## Context and authorship

Completed by Alan Salazar for the *Speech and Language Processing* course at UIE. The exercise statements and the data files were supplied by the course. Part of [Natural Language and Speech Processing](../README.md).
