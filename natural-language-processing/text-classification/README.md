# Text Classification and Integrated Text Pipeline

Two notebooks on classical text processing. The first represents short texts as bag-of-words and TF-IDF vectors and classifies them with multinomial Naive Bayes and logistic regression, including a Naive Bayes implementation in plain Python. The second is a 90-minute practical exam that chains sentence splitting, normalisation, tokenization, stopword removal, a bigram model and byte-pair encoding (BPE) on one paragraph.

## Results

| Exercise | Data | Result |
|---|---|---|
| Multinomial Naive Bayes (scikit-learn) | 8 sentences: 6 for training, 2 for testing | 1/2 correct on the test sentences |
| Logistic regression (scikit-learn) | Same split | 1/2 correct on the test sentences |
| Naive Bayes in plain Python | Fitted on the 8 sentences | 2/2 demonstration phrases labelled as expected; both reuse words from the training sentences |
| Integrated pipeline | One synthetic paragraph | 3 sentences, 39 tokens, 21 tokens after stopword and punctuation removal, 20 bigrams |
| BPE, 5 merges | `low lower newest widest` | `lo`, `low`, `es`, `est`, `est</w>` |

The two test sentences belong to different classes, so a constant prediction also classifies one of them correctly. The scikit-learn results therefore show no improvement over the baseline, which is expected with six training sentences.

## Method

### Classifiers

Texts are vectorised with `CountVectorizer`, and separately with `TfidfVectorizer` to inspect the weights. The Python implementation of Naive Bayes estimates class priors and token counts per class, applies add-one smoothing, and adds logarithms of probabilities to avoid numerical underflow:

$$\hat{c} = \arg\max_c \left[ \log P(c) + \sum_{w \in d} \log \frac{C(w, c) + 1}{\sum_{w'} C(w', c) + |V|} \right]$$

### Integrated pipeline

```mermaid
flowchart LR
    A[Paragraph] --> B[Sentence splitting]
    B --> C[Normalisation]
    C --> D[Case handling]
    D --> E[Word tokenization]
    E --> F[Stopword removal]
    F --> G[Bigrams]
    G --> H[Bigram model]
```

| Step | Operation |
|---|---|
| Sentence splitting | Regular expression that protects the periods of acronyms, then NLTK `sent_tokenize` |
| Normalisation | Periods removed from acronyms, heights converted to centimetres, amounts written in words |
| Case handling | Lowercasing, with acronyms and proper nouns preserved and multiword names joined by an underscore |
| Word tokenization | NLTK `word_tokenize` |
| Stopword removal | NLTK English list, with punctuation removed and entity names kept |
| Bigram model | Maximum likelihood estimates and `predict_next(prev_word, model, top_k)` |

For the input "He is 1.86m tall and met with researchers from U.P.C. and U.N.E.S.C.O.", the normalisation step produces "He is 186 centimeters tall and met with researchers from UPC and UNESCO." The query for the word after `OpenAI` returns `Sam_Altman` with probability 1.0, since that bigram is the only continuation in the paragraph.

The last question computes accuracy (0.8556), precision (0.8400), recall (0.8936) and F1 (0.8660) from a confusion matrix invented for the exercise, as the statement requests. These values illustrate the formulas and do not measure a model.

## Files

| File | Content |
|---|---|
| [`S05_1_exercises.ipynb`](S05_1_exercises.ipynb) | Bag of words, TF-IDF, Naive Bayes, logistic regression, Naive Bayes in Python |
| [`S06_3_lab_exercise.ipynb`](S06_3_lab_exercise.ipynb) | Integrated pipeline, bigram model, BPE, evaluation metrics |

## Getting started

```bash
cd natural-language-processing/text-classification
pip install jupyter scikit-learn nltk
python -m nltk.downloader punkt_tab stopwords
jupyter notebook S05_1_exercises.ipynb
```

## Limitations

- The labelled data has eight sentences. The results do not support a comparison between the classifiers. A larger classification experiment is described in [rnn-lstm](../rnn-lstm/).
- The list of proper nouns in the integrated pipeline is written for the given paragraph.
- The BPE function of the integrated notebook merges pairs by text replacement, which can match parts of longer symbols on larger corpora. The version in [tokenization](../tokenization/) compares complete symbols.

## Context and authorship

Completed by Alan Salazar for the *Speech and Language Processing* course at UIE. The statements and the example paragraph belong to the course. Part of [Natural Language and Speech Processing](../README.md).
