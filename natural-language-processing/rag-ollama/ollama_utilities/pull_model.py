import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")

url = f"{OLLAMA_URL}/api/pull"
headers = {
    'Content-Type': 'application/json'
}
payload = {
    'name': OLLAMA_MODEL
}

response = requests.post(url, headers=headers, data=json.dumps(payload))

if response.status_code == 200:
    print("Success:", response.text)
else:
    print("Error:", response.status_code, response.text)
