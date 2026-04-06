# Financial RAG Chatbot with Ollama Tool Calling

#### Author : Salazar Alan Ariel

## Links

- **Repository (this folder on GitHub):** [NLP_portfolio_salazar_alan/tree/main/rag-ollama](https://github.com/alanslzrr/NLP_portfolio_salazar_alan/tree/main/rag-ollama)
- **FinQA RAG dataset (Hugging Face):** [alanslzr/finqa-rag](https://huggingface.co/datasets/alanslzr/finqa-rag)

## Objective

On this lab i built a Retrieval-Augmented Generation (RAG) chatbot focused on financial question answering. the motivation is because on the main project of semester this is the topic. The system combines a curated financial corpus with a local LLM running on Ollama, and extends it with live market data through Ollama's tool calling feature and the Finnhub API.

The main goal is to answer financial questions using real document evidence (not hallucinated facts), and optionally enrich those answers with real-time stock prices when the user asks for them.

## Architecture

![RAG Pipeline](assets/rag_pipeline_noBg.svg)

The pipeline has three main stages:

1. **Retrieval** - The user question is embedded with `all-mpnet-base-v2` and compared against the pre-computed FinQA embeddings using FAISS. The top-k most relevant documents are retrieved.

2. **Generation** - The retrieved documents are formatted into a prompt and sent to Ollama's `/api/chat` endpoint with the tool schema included. Ollama decides whether to answer directly or call a tool first.

3. **Tool calling** - If the model decides it needs live market data, it calls `get_live_stock_snapshot(symbol)` which hits the Finnhub Quote API. The result is sent back to Ollama as a tool message, and the model generates the final answer incorporating the live data.

![Tool Calling Flow](assets/tool_calling_noBg.svg)

## Ollama Configuration

I use Ollama as the local inference server. The model runs on `http://localhost:11434` and I chose `qwen3.5:9b` because it supports tool calling and runs well on consumer hardware.

Key configuration choices:
- **`stream: false`** for tool calling requests, because tool calls need the complete response to parse function arguments before executing them.
- **`think: false`** to keep responses faster and avoid verbose reasoning output.
- **Tool schema** follows the [Ollama tool calling format](https://docs.ollama.com/features/tool-calling), where tools are defined as JSON schemas and passed in the `tools` field of the chat request.

The chat flow with tools uses two HTTP calls: the first sends the prompt with tools, and if the model returns `tool_calls`, I execute them and send a second request with the tool results appended as `role: "tool"` messages.

References:
- [Ollama API documentation](https://docs.ollama.com/api/chat)
- [Ollama tool calling](https://docs.ollama.com/features/tool-calling)

## Finnhub Integration

I added a single tool called `get_live_stock_snapshot(symbol)` that calls the [Finnhub Quote endpoint](https://finnhub.io/docs/api/quote). It returns: current price, daily change (absolute and percent), open, high, low, and previous close.

This tool is registered in the Ollama request as a JSON schema. The model decides autonomously when to call it based on the user's question. For example, if the user asks "What is the current price of AAPL?", the model will invoke the tool and incorporate the real-time data into its response.

References:
- [Finnhub API documentation](https://finnhub.io/docs/api)
- [Finnhub Quote endpoint](https://finnhub.io/docs/api/quote)

## Hugging Face Pipeline

The FinQA dataset from IBM Research contains ~8k financial Q&A pairs extracted from real SEC filings. The raw dataset uses a legacy loading script that is no longer compatible with modern versions of the `datasets` library, so I download the JSON files directly from the [original GitHub repository](https://github.com/czyssrs/FinQA) and parse them manually.

![Hugging Face Pipeline](assets/hf_pipeline_noBg.svg)

The pipeline has two steps:

1. **`prepare_finqa_dataset.py`** - Downloads the raw FinQA data, normalizes each example (serializes tables, joins text sections, extracts answers), and uploads the cleaned dataset to Hugging Face as [`alanslzr/finqa-rag`](https://huggingface.co/datasets/alanslzr/finqa-rag) on the `main` revision.

2. **`push_embeddings_to_hugging_face.py`** - Loads the cleaned dataset, generates embeddings for each document using `all-mpnet-base-v2`, and uploads the result to the `embedded` revision. This revision includes an `embeddings` column that the app loads at startup and indexes with FAISS.

By hosting both revisions on Hugging Face, the app can load the pre-computed embeddings at startup without recomputing them every time. Below we can see the final dataset hosted on Hugging Face, with columns for the question, answer, source split, FinQA ID, gold evidence, and the serialized text used for embedding.

![Hugging Face Dataset](assets/hugging-face-dataset.png)

## Value

The final system combines three capabilities that make it more useful than a basic chatbot:

- **Grounded answers** - Every response is backed by real financial documents from SEC filings. The model does not invent numbers or facts; it answers based on retrieved evidence.
- **Live market data** - Through Ollama's tool calling and Finnhub, the model can fetch real-time stock prices when the user asks for them, bridging the gap between historical documents and current market conditions.
- **Fully local inference** - The LLM runs entirely on Ollama, so there are no API costs for generation and no data leaves the machine.

## Live Testing

I tested the chatbot with different types of queries to verify both the RAG retrieval and the real-time tool calling.

### Apple stock price

In this example I asked the chatbot for the current price of Apple. The model called `get_live_stock_snapshot("AAPL")` through Finnhub and returned the price at $255.92, with a daily change of +$0.29 (+0.11%).

![Apple price - Chainlit](assets/test-apple-price-chainlit.png)

To verify the result, I compared it against the real Apple stock page at the same moment. The price, change, and percentage match exactly.

![Apple price - Real](assets/test-apple-real-price.png)

### Amazon stock price

I also tested with Amazon. The chatbot returned a price of $209.77 with a decrease of -$0.80 (-0.38%) from the previous close of $210.57.

![Amazon price - Chainlit](assets/test-amazon-price-chainlit.png)

Again, comparing with the real Amazon stock page confirms the data is accurate and pulled in real time from Finnhub.

![Amazon price - Real](assets/test-amazon-real-price.png)

### RAG document retrieval

In this example I asked "What financial trends are described in the context?" to test the RAG pipeline without triggering the Finnhub tool. The model retrieved relevant documents from the FinQA corpus and answered based on the financial context about institutional client services, market-making strategies, and mortgage market activities. No tool was called because the question was about historical document content, not live market data.

![RAG test - Hugging Face data](assets/test-hugging-data-rag.png)

## Setup

### Environment variables

Create a `.env` file:

```bash
HF_TOKEN=your_hugging_face_token # need some permision on the repo created 
FINNHUB_API_KEY=your_finnhub_api_key #easy to obtain, not more than thre clicks
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen3.5:9b
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Prepare the dataset

```bash
python -m text_embeddings_finance.prepare_finqa_dataset
python -m text_embeddings_finance.push_embeddings_to_hugging_face
```

### Run Ollama

Use your local Ollama installation:

```bash
ollama pull qwen3.5:9b
```

### Run the app

```bash
chainlit run ui_chainlit.py
```
