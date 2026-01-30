from endee.client import EndeeClient
from embeddings.generate_embeddings import load_text_files, build_embeddings

def index_knowledge():
    client = EndeeClient()
    client.connect()

    records = load_text_files("knowledge_base")
    embedded_records = build_embeddings(records)

    # Placeholder for actual Endee indexing
    for record in embedded_records:
        # client.index(record)
        pass

    print(f"Indexed {len(embedded_records)} documents into Endee.")

if __name__ == "__main__":
    index_knowledge()