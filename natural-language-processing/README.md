# Speech & NLP Coursework: Whisper, MarianMT, and a FinQA-Grounded RAG App

**Author:** Salazar Alan Ariel
**Course:** Speech and Language Processing — Intelligent Systems Engineering, 3rd year (2nd semester)

A topic-organized walkthrough of Natural Language Processing: from classical text-processing foundations to modern Large Language Models, retrieval-augmented generation, and speech pipelines. Each topic folder is self-contained — its README explains the theory, lists the notebooks, and links back to this index.

---

## Learning arc

```
Foundations ─► Tokenization ─► Language Models ─► Classification ─► Embeddings
                                                                         │
                                                                         ▼
                                                                     RNN/LSTM
                                                                         │
                                                                         ▼
                                                                  LLMs & RAG ─► Speech
                                                                                  │
                                                                                  ▼
                                                                      RAG Financial Chatbot
```

The progression follows the classical-to-modern axis of NLP. Early topics establish the mechanics of working with text (regex, tokenization, vocabulary). Middle topics introduce statistical and neural models for prediction and classification. Later topics move into pre-trained transformers, local LLM deployment, and grounded generation. The speech track mirrors the same pipeline in audio. The chatbot at the end ties retrieval, generation, and tool calling into a single application.

---

## Topics

| Topic | Folder |
|---|---|
| Python foundations for NLP | [foundations](foundations/) |
| Tokenization, regex, Unicode & BPE | [tokenization](tokenization/) |
| N-gram language models | [language-models](language-models/) |
| Text classification & integrated NLP lab | [text-classification](text-classification/) |
| Word embeddings | [embeddings](embeddings/) |
| RNN, LSTM & sentiment on financial tweets | [rnn-lstm](rnn-lstm/) |
| Local LLMs, masked LMs & RAG | [llms-and-rag](llms-and-rag/) |
| Speech: ASR, TTS & speech-to-speech translation | [speech](speech/) |
| RAG financial chatbot with Ollama tool calling | [rag-financial-chatbot](rag-financial-chatbot/) |

---

## Concept index

The same idea recurs in multiple folders, refined each time. This index makes the cross-cutting threads explicit.

| Concept | Where it appears |
|---|---|
| Tokenization (word / subword) | [tokenization](tokenization/), [language-models](language-models/), [text-classification](text-classification/) |
| Regular expressions | [tokenization](tokenization/), [text-classification](text-classification/) |
| Byte-Pair Encoding (BPE) | [tokenization](tokenization/), [text-classification](text-classification/) |
| N-gram LM, smoothing, perplexity | [language-models](language-models/), [text-classification](text-classification/) |
| TF-IDF / Bag-of-Words | [text-classification](text-classification/), [llms-and-rag](llms-and-rag/) |
| Naive Bayes / Logistic Regression | [text-classification](text-classification/) |
| Word embeddings (Word2Vec, GloVe) | [embeddings](embeddings/) |
| RNN / LSTM / BiLSTM | [rnn-lstm](rnn-lstm/) |
| BERT (masked LM) | [llms-and-rag](llms-and-rag/) |
| Sentence embeddings | [llms-and-rag](llms-and-rag/), [rag-financial-chatbot](rag-financial-chatbot/) |
| FAISS vector search | [llms-and-rag](llms-and-rag/), [rag-financial-chatbot](rag-financial-chatbot/) |
| Retrieval-Augmented Generation (RAG) | [llms-and-rag](llms-and-rag/), [rag-financial-chatbot](rag-financial-chatbot/) |
| Tool calling / function calling | [rag-financial-chatbot](rag-financial-chatbot/) |
| Ollama (local LLM REST) | [llms-and-rag](llms-and-rag/), [rag-financial-chatbot](rag-financial-chatbot/) |
| LM Studio | [llms-and-rag](llms-and-rag/) |
| Hugging Face Transformers | [llms-and-rag](llms-and-rag/), [speech](speech/), [rag-financial-chatbot](rag-financial-chatbot/) |
| ASR (Whisper) | [speech](speech/) |
| TTS (gTTS, Tacotron2 + HiFiGAN) | [speech](speech/) |
| Machine Translation (MarianMT) | [speech](speech/) |
| Audio classification (AudioSet) | [speech](speech/) |
| Evaluation: Accuracy / Precision / Recall / F1 | [text-classification](text-classification/), [rnn-lstm](rnn-lstm/), [llms-and-rag](llms-and-rag/) |
| LLM-as-judge | [llms-and-rag](llms-and-rag/) |

---

## Tech stack

| Layer | Tools |
|---|---|
| Core Python / data | Python 3.11, Pandas, NumPy |
| Classical NLP | NLTK, regex, scikit-learn |
| Embeddings | Gensim, sentence-transformers |
| Deep learning | PyTorch |
| Transformers / LLMs | Hugging Face `transformers`, Ollama, LM Studio |
| Vector search | FAISS |
| Speech | OpenAI Whisper, gTTS, Coqui TTS (Tacotron2 + HiFiGAN), librosa |
| App / UI | Chainlit |
| External APIs | Finnhub (live market data), Hugging Face Hub |

---

## Running the notebooks

A single shared virtualenv at the repo root covers most folders:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
```

The `llms-and-rag`, `speech` and `rag-financial-chatbot` folders ship their own `requirements.txt` (heavier deps: torch, whisper, TTS, faiss, chainlit). Install them per folder when needed.

For the LLM-based work (`llms-and-rag` and the chatbot) you also need a local Ollama instance:

```bash
ollama serve
ollama pull qwen3.5:9b
```

---

## Repository layout

```
NLP_portfolio_salazar_alan/
├── README.md                       ← this file
├── foundations/                 ← Python building blocks
├── tokenization/                ← regex, Unicode, BPE, morphology
├── language-models/             ← bigrams, MLE, smoothing, perplexity
├── text-classification/         ← BoW, TF-IDF, NB, LR + integrated lab
├── embeddings/                  ← Word2Vec, GloVe, Skip-gram
├── rnn-lstm/                    ← RNN, LSTM, BiLSTM + financial-tweet sentiment
├── llms-and-rag/                ← Ollama vs LM Studio vs HF, BERT, FAISS, RAG
├── speech/                      ← Whisper, gTTS, Tacotron2+HiFiGAN, MarianMT
└── rag-financial-chatbot/          ← FinQA RAG + Ollama tool calling + Chainlit UI
```
