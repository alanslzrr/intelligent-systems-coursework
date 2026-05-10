# 07 — Local LLMs, Masked Language Models & RAG

[← Back to portfolio](../README.md)

## What this is about

Two related topics merged into one folder because they form a single story:
- **How to run LLMs locally** — comparing Ollama, LM Studio, and Hugging Face Transformers on the same task
- **What to do with them** — masked-language modelling with BERT, sentence embeddings, FAISS retrieval, and Retrieval-Augmented Generation (RAG)

This is the conceptual prequel to the [RAG financial chatbot](../rag-financial-chatbot/README.md).

## Part A — Three ways to run an LLM locally

### 1. Ollama — REST API + CLI
- Daemon on `http://localhost:11434`
- Two endpoints: `/api/chat` (OpenAI-style messages) and `/api/generate` (raw prompt)
- Also exposes an **OpenAI-compatible** endpoint at `http://localhost:11434/v1`, so any OpenAI SDK works unchanged
- Pull and run with one command:
  ```bash
  ollama pull qwen3.5:9b
  ollama run qwen3.5:9b
  ```

### 2. LM Studio — Desktop GUI + local server
- Mac/Windows desktop app for browsing, downloading and testing models
- One-click "Local Server" exposes an OpenAI-compatible API on `http://localhost:1234/v1`
- Strong UI for inspecting reasoning / "thinking" traces
- Best for interactive exploration; slightly verbose output by default

### 3. Hugging Face `transformers` — direct Python
- No server. Load the model into memory and call it from your script:
  ```python
  from transformers import pipeline
  pipe = pipeline("text-generation", model="...", device="mps")
  ```
- Maximum control; pays the model-loading cost on every cold start
- Auto-detects CUDA / Apple MPS / CPU

### The benchmark
Twelve labeled samples (4 Positive, 4 Negative, 4 Neutral) classified by all three tools with the same prompt.

| Tool | Wall time (12 samples) | Output format | Accuracy |
|---|---|---|---|
| **Ollama** | ~80 s | clean JSON, easy to parse | 100% |
| **LM Studio** | **~12 s** | sometimes leaks "thinking" trace | 100% |
| **Hugging Face** | ~222 s | accurate but slow cold start | 100% |

| Concern | Pick |
|---|---|
| Production-style API on a server / container | **Ollama** |
| Quick exploration, swapping models, debugging | **LM Studio** |
| Tight control of generation, custom training | **Hugging Face** |

## Part B — BERT, sentence embeddings & RAG

### BERT as a Masked Language Model
- `bert-base-uncased` via the `fill-mask` pipeline
- Predicts the most likely tokens for `[MASK]` positions, with confidence scores
  ```
  "Paris is the [MASK] of France." → "capital" (0.97)
  ```
- Demonstrates BERT's bidirectional context: it sees both sides of the masked token

### Sentence embeddings
- `sentence-transformers` (`all-MiniLM-L6-v2`)
- Each sentence → a 384-dim dense vector
- **Cosine similarity** between vectors approximates semantic similarity — the foundation of every retrieval system that follows.

### Vector search with FAISS
```
sentences ──► embeddings (n × d)
                 │
                 ▼
         faiss.IndexFlatL2 (n × d)
                 │
                 ▼
       query vector ──► top-k nearest
```
- `IndexFlatL2`: exact L2 search (good baseline before approximate indices)
- Sub-millisecond retrieval on small/medium corpora

### TF-IDF retrieval (baseline)
- `sklearn`'s `TfidfVectorizer` + cosine similarity
- The classical sparse-retrieval baseline that any dense retriever has to beat
- Often surprisingly competitive

### RAG (Retrieval-Augmented Generation)
The full loop:
```
question
   │
   ▼
embed → FAISS → top-k context documents
   │
   ▼
prompt = "Use this context: {ctx}\nQuestion: {q}"
   │
   ▼
local LLM (Ollama qwen3.5:9b)
   │
   ▼
grounded answer
```
- Retrieval is the cheap step; generation is the expensive step
- The LLM never sees the whole corpus, only the top-k slice — that is what scales

### LLM-as-judge
- A second LLM call scores each generated answer 1–5 against a reference
- Achieved an average of **5.0/5** on the curated NLP knowledge base
- Demonstrates an automatic evaluation loop without human labels

## Why this matters

This is the architecture behind ChatGPT-with-files, Notion AI, and almost every "chat with your docs" product. The pieces are simple individually; the value is in chaining them — and in knowing the trade-offs of where the LLM actually runs.

## Files

| File | Purpose |
|---|---|
| [S10_1_exercises.ipynb](S10_1_exercises.ipynb) | Side-by-side Ollama / LM Studio / HF benchmark |
| [S11_1_exercises.ipynb](S11_1_exercises.ipynb) | BERT, sentence embeddings, FAISS, TF-IDF, RAG, LLM-judge |
| `requirements.txt` | Pinned dependencies |

## How to run

```bash
pip install -r requirements.txt

# For the LLM examples:
ollama serve &
ollama pull qwen3.5:9b
# (LM Studio: install GUI, load a model, click "Start Server")

jupyter notebook S10_1_exercises.ipynb     # local-LLM comparison
jupyter notebook S11_1_exercises.ipynb     # BERT + RAG
```

---

[← RNN & LSTM](../rnn-lstm/README.md) · [Back to portfolio](../README.md) · [Next: Speech →](../speech/README.md)
