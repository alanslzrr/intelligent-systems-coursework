from datasets import load_dataset

from text_embeddings.generate_embeddings import create_embeddings, push_to_huggingface

HUB_PATH = "alanslzr/finqa-rag"
BATCH_SIZE = 16


def main():
    dataset = load_dataset(HUB_PATH, split="train")
    embeddings = create_embeddings(dataset, BATCH_SIZE)
    push_to_huggingface(embeddings, HUB_PATH, revision="embedded")
    print(f"Uploaded embeddings to {HUB_PATH}.")


if __name__ == "__main__":
    main()
