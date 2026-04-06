import os

from datasets import DatasetDict
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

token = os.getenv("HF_TOKEN") or os.getenv("HF")
if token:
    os.environ["HF_TOKEN"] = token

ST = SentenceTransformer("all-mpnet-base-v2")


def embed(batch):
    return {"embeddings": ST.encode(batch["text"]).tolist()}


def create_embeddings(dataset, batch_size):
    return dataset.map(embed, batched=True, batch_size=batch_size)


def push_to_huggingface(dataset, hub_path, revision):
    dataset_dict = DatasetDict({"train": dataset})
    dataset_dict.push_to_hub(hub_path, revision=revision)