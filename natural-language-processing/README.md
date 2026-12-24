# Natural Language and Speech Processing

Coursework of the *Speech and Language Processing* course, part of the degree in Intelligent Systems Engineering at UIE (A Coruña, Spain). Sixteen Jupyter notebooks in eight folders move from string handling and tokenization to n-gram language models, linear text classifiers, word embeddings, recurrent networks, masked and local language models, retrieval-augmented generation (RAG), and speech recognition, translation and synthesis. The main experiment is an LSTM sentiment classifier for financial tweets, written in PyTorch, which reaches a validation accuracy of 0.7353 and a macro F1 of 0.6152, against 0.6558 and 0.2640 for a classifier that always predicts the majority class.

![Confusion matrix and F1 score per class of the LSTM sentiment classifier on the 2,388 validation tweets](rnn-lstm/figures/lstm-validation-results.png)

*Validation results of the LSTM sentiment classifier, plotted from the saved output of [`S09_lab02_LSTM.ipynb`](rnn-lstm/lab-02/S09_lab02_LSTM.ipynb).*

## Results

All results are taken from the saved notebook outputs. The majority-class values are computed from the class counts of the validation file.

| Lab | Experiment | Data | Result | Reference |
|---|---|---|---|---|
| [rnn-lstm](rnn-lstm/) | LSTM sentiment classifier, 3 classes | 9,543 training and 2,388 validation tweets | Validation accuracy **0.7353**, macro F1 **0.6152** | Majority class: 0.6558 and 0.2640 |
| [llms-and-rag](llms-and-rag/) | Zero-shot sentiment with a local LLM (`qwen3.5:9b`, Ollama) | 12 sentences written for the exercise, 4 per class | 12/12 correct | 4/12 for any constant prediction |
| [llms-and-rag](llms-and-rag/) | TF-IDF retrieval and answer generation | 12 passages, 10 questions | Relevant passage in the top 2 for 8/8 answerable questions; 2/2 unanswerable questions declined | None |
| [llms-and-rag](llms-and-rag/) | BERT masked-token prediction | 1 sentence | `capital` predicted with probability 0.9969 | None |
| [speech](speech/) | English speech to Spanish speech | 1 podcast excerpt | 45.4 s of synthesised Spanish speech; translation quality not measured | None |
| [language-models](language-models/) | Bigram model with add-one smoothing | 3-sentence corpus, vocabulary of 9 | Perplexity 4.69 on one sentence | 9 for a uniform model |
| [text-classification](text-classification/) | Naive Bayes and logistic regression | 6 training and 2 test sentences | 1/2 correct for both models | 1/2 for a constant prediction |

## Labs

### 1. Foundations

- **Objective:** practise the Python operations used by text pipelines.
- **Technique:** string algorithms, dictionaries and sets, text file processing, tabular processing.
- **Frameworks:** Python standard library, pandas.
- **Data:** a 25 KB text file and a four-row table created in the notebook.
- **Result:** 60 of the 80 proposed exercises are solved. See [foundations](foundations/).

### 2. Tokenization

- **Objective:** split raw text into sentences, words and subwords.
- **Technique:** regular expressions, sentence segmentation, type and token counts, affix stripping, byte-pair encoding (BPE) written in Python.
- **Frameworks:** Python `re` module, spaCy (`en_core_web_sm`).
- **Data:** a short synthetic business text and the complete works of Shakespeare from Project Gutenberg.
- **Result:** on the same text, a regular-expression splitter finds 2 sentences and spaCy finds the correct 3. See [tokenization](tokenization/).

### 3. Language models

- **Objective:** estimate and evaluate the probability of word sequences.
- **Technique:** bigram maximum likelihood estimation, add-one smoothing, perplexity.
- **Frameworks:** Python standard library.
- **Data:** toy corpora of three to four sentences.
- **Result:** unseen bigrams give a sentence probability of zero without smoothing; the smoothed model has a perplexity of 4.69 on one test sentence. See [language-models](language-models/).

### 4. Text classification

- **Objective:** represent documents as vectors, classify them, and chain the previous techniques in one pipeline.
- **Technique:** bag of words, TF-IDF, multinomial Naive Bayes (scikit-learn and a Python implementation), logistic regression, text normalisation, bigram prediction, BPE.
- **Frameworks:** scikit-learn, NLTK.
- **Data:** eight short sentences written for the exercise and one synthetic paragraph.
- **Result:** working implementations; the data is too small to compare the classifiers. See [text-classification](text-classification/).

### 5. Embeddings

- **Objective:** use and build dense word representations.
- **Technique:** similarity and analogy queries, Word2Vec training, mean-pooled embedding classifier, skip-gram forward pass.
- **Frameworks:** Gensim, PyTorch.
- **Data:** pre-trained GloVe vectors (`glove-wiki-gigaword-50`) and a five-sentence corpus.
- **Result:** *king - man + woman* returns *queen* (0.8524); *paris - france + spain* returns *aires* instead of *madrid*. See [embeddings](embeddings/).

### 6. RNN and LSTM

- **Objective:** model word order with recurrent networks and classify the sentiment of financial tweets.
- **Technique:** RNN, LSTM and bidirectional LSTM modules, a character-level language model, and an LSTM classifier with a learned embedding layer.
- **Frameworks:** PyTorch, pandas, scikit-learn.
- **Data:** 11,931 tweets labelled Bearish, Bullish or Neutral.
- **Result:** validation accuracy 0.7353 and macro F1 0.6152. The F1 score is 0.4090 for Bearish, 0.5701 for Bullish and 0.8666 for Neutral. See [rnn-lstm](rnn-lstm/).

### 7. LLMs and RAG

- **Objective:** run language models on a local machine and ground their answers in retrieved text.
- **Technique:** BERT masked-token prediction, sentence embeddings, FAISS search, TF-IDF retrieval, prompted sentiment classification, answer generation, and scoring by a language model.
- **Frameworks:** Ollama, LM Studio, Hugging Face Transformers, sentence-transformers, FAISS, scikit-learn.
- **Data:** 12 labelled sentences and a knowledge base of 12 passages, both written for the exercise.
- **Result:** 12/12 sentences classified correctly with Ollama; mean score of 5.00 out of 5 on 10 questions, assigned by the same model that generated the answers. See [llms-and-rag](llms-and-rag/).

### 8. Speech

- **Objective:** transcribe, synthesise, classify and translate speech.
- **Technique:** Whisper speech recognition and translation, neural and API speech synthesis, audio event classification, and a recognition, translation and synthesis chain.
- **Frameworks:** OpenAI Whisper, Coqui TTS (Tacotron 2, HiFi-GAN, VITS), gTTS, SpeechRecognition, Transformers (MarianMT, Audio Spectrogram Transformer), librosa.
- **Data:** one English podcast recording, which is not distributed, and synthesised clips.
- **Result:** an English-to-Spanish speech chain that runs to completion on the first 512 tokens of the transcript. See [speech](speech/).

### Related project

The retrieval work continues in a separate repository, [finqa-rag-chatbot](https://github.com/alanslzrr/finqa-rag-chatbot): a question-answering application over the FinQA corpus with hybrid BM25 and dense retrieval, a local LLM, tool calling and a Chainlit interface.

## Repository structure

```text
natural-language-processing/
├── foundations/           Python exercises and their text and CSV files
├── tokenization/          Regular expressions, spaCy, BPE; Project Gutenberg texts
├── language-models/       Bigram models, smoothing, perplexity
├── text-classification/   Naive Bayes, logistic regression, integrated pipeline
├── embeddings/            GloVe, Word2Vec, skip-gram
├── rnn-lstm/              Recurrent networks
│   └── lab-02/            Financial tweet classifier and its data
├── llms-and-rag/          Local LLMs, BERT, FAISS, RAG
└── speech/                Recognition, synthesis, classification, translation
    └── outputs/           Audio files generated by the notebooks
```

## Getting started

The notebooks of labs 1 to 6 run in one environment on the CPU. Python 3.12 was used.

```bash
cd natural-language-processing
python3.12 -m venv .venv
source .venv/bin/activate
pip install jupyter pandas scikit-learn nltk spacy gensim torch
python -m nltk.downloader punkt_tab stopwords
jupyter notebook
```

Open each notebook from its own folder, since the data paths are relative. The remaining labs need additional software, described in their READMEs:

| Lab | Requirements |
|---|---|
| [llms-and-rag](llms-and-rag/README.md#getting-started) | `llms-and-rag/requirements.txt`, Ollama with `qwen3.5:9b`, LM Studio for the comparison |
| [speech](speech/README.md#getting-started) | FFmpeg, Python 3.11 for the translation lab, an English recording |

## Limitations

- Apart from the tweet dataset, the experiments use toy corpora or a few examples written for the exercise. Their results check the implementations and do not estimate general performance.
- The LSTM classifier is evaluated on a validation split with one random seed. No separate test split is used.
- Two notebooks contain unsolved exercise statements: `tokenization/S02_4_exercises.ipynb`, where only one exercise has code, and `foundations/S01_exercises.ipynb`, where 20 exercises are not answered.
- The Ollama, LM Studio and speech notebooks depend on local servers, external APIs or a recording that is not included.

## Context and authorship

The notebooks were completed by Alan Salazar in the third year, second semester, of the degree. The exercise statements belong to the course. Pre-trained models, vectors and datasets belong to their authors and are credited in each README.

## Licence

The code written by Alan Salazar is distributed under the [MIT License](../LICENSE) of the repository. The licence does not cover the exercise statements, the datasets, the texts or the transcripts, which keep their own terms. In particular, the Shakespeare edition in `tokenization/books/` is copyrighted and restricted to non-commercial use, as stated in the file header.
