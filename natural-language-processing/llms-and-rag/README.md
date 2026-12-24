# Local Language Models, BERT and Retrieval-Augmented Generation

Two notebooks on using pre-trained language models on a local machine. The first runs the same sentiment task through Ollama, LM Studio and Hugging Face Transformers. The second covers masked-token prediction with BERT, sentence embeddings, vector search with FAISS, and a retrieval-augmented generation (RAG) pipeline that combines TF-IDF retrieval with a local LLM. The evaluation sets are small and were written for the exercises, so the results verify that the pipelines work and are not benchmarks.

## Results

| Experiment | Model | Data | Result |
|---|---|---|---|
| Sentiment classification, 3 classes | `qwen3.5:9b` through Ollama | 12 sentences, 4 per class | 12/12 correct in 595.72 s; a constant prediction gives 4/12 |
| Masked-token prediction | `bert-base-uncased` | "Paris is the [MASK] of France." | `capital`, probability 0.9969 |
| Sentence similarity | `all-MiniLM-L6-v2` | 3 sentences | Cosine similarity 0.549 for a paraphrase pair, below 0.095 for the unrelated pairs |
| Vector search | `all-MiniLM-L6-v2`, FAISS `IndexFlatL2` | 5 sentences | Query "How do neural networks work?" returns the deep learning sentence first |
| RAG retrieval | TF-IDF, cosine similarity, top 2 | 12 passages, 8 answerable questions | Relevant passage ranked first for 6/8 and in the top 2 for 8/8 |
| RAG answers | `qwen3.5:9b` | 10 questions | 2/2 unanswerable questions declined; mean judge score 5.00 out of 5 |

The judge score has limited value as evidence. The judge is the same model that generated the answers, it scored only ten questions, and every score is 5. The generated answers are nearly literal copies of the retrieved passages.

## Method

### Local execution of language models

| Tool | Access | Model used |
|---|---|---|
| Ollama | Native REST API and OpenAI-compatible endpoint, port 11434 | `qwen3.5:9b` |
| LM Studio | OpenAI-compatible endpoint, port 1234 | `qwen/qwen3.5-9b` |
| Hugging Face Transformers | In-process `pipeline` | `TinyLlama-1.1B-Chat-v1.0`, `Qwen2.5-1.5B-Instruct` |

One movie review was sent to the three tools with a request for a JSON answer. All three returned Positive. Two differences appeared in the output format: Ollama and Transformers returned valid JSON, while LM Studio returned a truncated reasoning trace from which the parser recovered the label.

| Tool | Time for one review (s) | Conditions |
|---|---|---|
| Ollama | 79.79 | 9B model |
| LM Studio | 11.61 | Model loaded in LM Studio at the time (`local-model`), output limited to 220 tokens per request |
| Transformers | 221.97 | 1.5B model, loading time included |

These times are not a comparison of the tools, since the models, output limits and loading conditions differ.

The evaluation cell on 12 sentences is written for the three tools, with `cardiffnlp/twitter-roberta-base-sentiment-latest` as the Transformers model. The saved output only contains the Ollama results. No accuracy is reported here for the other two.

### Retrieval-augmented generation

```mermaid
flowchart LR
    Q[Question] --> T[TF-IDF vector]
    K[12 passages] --> T
    T --> R[Top 2 by cosine similarity]
    R --> P[Prompt: answer only from the context]
    Q --> P
    P --> G[qwen3.5:9b, Ollama]
    G --> A[Answer]
    A --> J[Judge: same model, score 1 to 5]
    V[Reference answer] --> J
```

The prompt instructs the model to state when the answer is not in the context. Two of the ten questions, on a football world cup and on the boiling point of mercury, test this behaviour. The judge receives the question, the retrieved context, the reference answer and the generated answer. FAISS and the sentence embeddings are used in a separate exercise and are not part of this pipeline.

## Files

| File | Content |
|---|---|
| [`S10_1_exercises.ipynb`](S10_1_exercises.ipynb) | Ollama, LM Studio and Transformers; sentiment evaluation |
| [`S11_1_exercises.ipynb`](S11_1_exercises.ipynb) | BERT, sentence embeddings, FAISS, TF-IDF retrieval, RAG and judge |
| `requirements.txt` | Python dependencies, without pinned versions |

## Getting started

[Ollama](https://ollama.com/) must be installed and running on port 11434.

```bash
cd natural-language-processing/llms-and-rag
python3.12 -m venv .venv
source .venv/bin/activate
pip install jupyter -r requirements.txt
ollama pull qwen3.5:9b
jupyter notebook S11_1_exercises.ipynb
```

`S10_1_exercises.ipynb` also requires [LM Studio](https://lmstudio.ai/) with a Qwen 3.5 9B model loaded and its local server started on port 1234. The first three exercises of `S11_1_exercises.ipynb` run without Ollama.

## Limitations

- The evaluation sets have 12 sentences and 10 questions, both written for the exercise. The sentences are short and unambiguous.
- In the sentiment evaluation, request errors and unparseable answers are counted as Neutral, which can hide failures.
- The RAG answers have no human evaluation and no comparison with the model without retrieval.
- Results depend on the local hardware and on the model versions served by Ollama and LM Studio.

## Related project

[finqa-rag-chatbot](https://github.com/alanslzrr/finqa-rag-chatbot) applies retrieval-augmented generation to the FinQA corpus, with hybrid BM25 and dense retrieval, tool calling and a Chainlit interface.

## Context and authorship

Completed by Alan Salazar for the *Speech and Language Processing* course at UIE. The statements belong to the course. The models belong to their respective authors: Google (BERT), Alibaba Cloud (Qwen), the TinyLlama project, Cardiff NLP and the Sentence Transformers project. Part of [Natural Language and Speech Processing](../README.md).
