This module prepares text data from the knowledge_base directory
for semantic embedding and indexing into a vector database.

Input sources:
- knowledge_base/diseases/
- knowledge_base/symptoms/
- knowledge_base/treatments/

Each text file is converted into a vector embedding and later
indexed for retrieval-augmented generation (RAG).

This module does not perform model training or inference.