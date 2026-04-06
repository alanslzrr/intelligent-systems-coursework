import io
import json
import os
import zipfile

import requests
from datasets import Dataset, DatasetDict, concatenate_datasets
from dotenv import load_dotenv

_GIT_ARCHIVE_URL = "https://github.com/czyssrs/FinQA/archive/refs/heads/main.zip"
_SPLITS = {"train": "train.json", "validation": "dev.json", "test": "test.json"}
TARGET_HUB_PATH = "alanslzr/finqa-rag"


def configure_hugging_face_token():
    load_dotenv()
    token = os.getenv("HF_TOKEN") or os.getenv("HF")
    if token:
        os.environ["HF_TOKEN"] = token


def join_sections(values):
    return " ".join(
        str(value).strip() for value in values if value and str(value).strip()
    )


def serialize_table(table):
    if not table:
        return "No financial table available."

    cleaned_rows = []
    for row in table:
        cleaned_row = [str(cell).strip() for cell in row if str(cell).strip()]
        if cleaned_row:
            cleaned_rows.append(cleaned_row)

    if not cleaned_rows:
        return "No financial table available."

    if len(cleaned_rows) == 1:
        return " | ".join(cleaned_rows[0])

    header = cleaned_rows[0]
    serialized_rows = []
    for row in cleaned_rows[1:]:
        pairs = []
        for idx, value in enumerate(row):
            column_name = header[idx] if idx < len(header) else f"column_{idx + 1}"
            pairs.append(f"{column_name}: {value}")
        if pairs:
            serialized_rows.append("; ".join(pairs))

    return "\n".join(serialized_rows) if serialized_rows else " | ".join(header)


def normalize_example(example):
    pre_text = join_sections(example.get("pre_text", []))
    post_text = join_sections(example.get("post_text", []))
    table_text = serialize_table(example.get("table", []))
    answer = example.get("final_result") or example.get("answer") or ""
    gold_evidence = join_sections(example.get("gold_inds", []))

    text = (
        "Financial report context:\n"
        f"{pre_text or 'No opening context available.'}\n\n"
        "Financial table:\n"
        f"{table_text}\n\n"
        "Additional report context:\n"
        f"{post_text or 'No extra context available.'}"
    )

    return {
        "finqa_id": example.get("id", ""),
        "source_split": example.get("source_split", ""),
        "question": example.get("question", ""),
        "answer": answer,
        "gold_evidence": gold_evidence,
        "text": text,
    }


def _parse_example(raw):
    return {
        "id": raw["id"],
        "pre_text": raw["pre_text"],
        "post_text": raw["post_text"],
        "table": raw["table"],
        "question": raw["qa"]["question"],
        "answer": raw["qa"]["answer"],
        "final_result": str(raw["qa"]["steps"][-1]["res"]),
        "program_re": str(raw["qa"]["program"]),
        "gold_inds": list(raw["qa"]["gold_inds"].values()),
    }


def load_all_splits():
    resp = requests.get(_GIT_ARCHIVE_URL)
    resp.raise_for_status()
    archive = zipfile.ZipFile(io.BytesIO(resp.content))

    datasets_by_split = []
    for split_name, filename in _SPLITS.items():
        path = f"FinQA-main/dataset/{filename}"
        raw_examples = json.loads(archive.read(path))
        records = [_parse_example(ex) for ex in raw_examples]
        split_dataset = Dataset.from_list(records)
        split_dataset = split_dataset.add_column(
            "source_split", [split_name] * len(split_dataset)
        )
        datasets_by_split.append(split_dataset)

    return concatenate_datasets(datasets_by_split)


def main():
    configure_hugging_face_token()
    dataset = load_all_splits()
    normalized_dataset = dataset.map(
        normalize_example,
        remove_columns=dataset.column_names,
    )

    DatasetDict({"train": normalized_dataset}).push_to_hub(
        TARGET_HUB_PATH,
        revision="main",
    )
    print(f"Uploaded dataset to {TARGET_HUB_PATH}.")


if __name__ == "__main__":
    main()
