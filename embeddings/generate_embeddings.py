import os
import json
from typing import List, Dict
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def generate_embedding(text: str):
    """
    Generate a real semantic embedding for the given text.
    """
    return model.encode(text).tolist()


def load_text_files(base_path: str) -> List[Dict]:
    records = []

    for category in ["diseases", "symptoms", "treatments"]:
        folder_path = os.path.join(base_path, category)

        for filename in os.listdir(folder_path):
            if filename.endswith(".txt"):
                file_path = os.path.join(folder_path, filename)

                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read().strip()

                record = {
                    "id": f"{category}_{filename.replace('.txt', '')}",
                    "category": category,
                    "disease": filename.replace(".txt", ""),
                    "text": content
                }

                records.append(record)

    return records


def build_embeddings(records: List[Dict]) -> List[Dict]:
    embedded_records = []

    for record in records:
        vector = generate_embedding(record["text"])

        embedded_record = {
            "id": record["id"],
            "category": record["category"],
            "disease": record["disease"],
            "embedding": vector,
            "text": record["text"]
        }

        embedded_records.append(embedded_record)

    return embedded_records


if __name__ == "__main__":
    BASE_PATH = "knowledge_base"

    records = load_text_files(BASE_PATH)
    embedded_records = build_embeddings(records)

    print(f"Prepared {len(embedded_records)} documents for embedding.")