import asyncio
import os

import chainlit as cl
from datasets import load_dataset
from dotenv import load_dotenv
from rag.prompts import SYS_PROMPT
from rag.rag_functions import rag_chatbot
from sentence_transformers import SentenceTransformer

ST = SentenceTransformer("all-mpnet-base-v2")

load_dotenv()
token = os.getenv("HF_TOKEN") or os.getenv("HF")
if token:
    os.environ["HF_TOKEN"] = token

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")

hub_path = "alanslzr/finqa-rag"
dataset = load_dataset(hub_path, revision="embedded")
data = dataset["train"]
data = data.add_faiss_index("embeddings")

url = f"{OLLAMA_URL}/api/chat"

headers = {
        'Content-Type': 'application/json'
    }

payload = {
        'model': OLLAMA_MODEL,
        'think': False,
        'messages': [
            {
                'role': 'user',
                'content': ''
            }
        ]
    }

k = 2

@cl.on_message
async def main(message: cl.Message):
    final_answer = await cl.Message(content="").send()
    loop = asyncio.get_event_loop()
    output = await loop.run_in_executor(
        None, rag_chatbot, ST, data, SYS_PROMPT, message.content, k, payload, url, headers
    )
    final_answer.content = output["content"]
    await final_answer.update()