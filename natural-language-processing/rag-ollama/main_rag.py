import os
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

hub_path = "alanslzr/finqa-rag"
dataset = load_dataset(hub_path, revision="embedded")
data = dataset["train"]
data = data.add_faiss_index("embeddings")

prompt = "What financial risks are mentioned in these documents?"
k = 3

print(rag_chatbot(ST, data, SYS_PROMPT, prompt, k, payload, url, headers))