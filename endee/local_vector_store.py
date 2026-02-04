#!/usr/bin/env python3
"""
Local Vector Store Implementation
Fallback solution when Endee API is not accessible
"""
import os
import json
import pickle
import numpy as np
from typing import List, Dict
import sys

# Add parent directory to path to import embeddings module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from embeddings.generate_embeddings import load_text_files, generate_embedding

class LocalVectorStore:
    def __init__(self, storage_path: str = None):
        if storage_path is None:
            # Use absolute path relative to this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            storage_path = os.path.join(current_dir, "local_vector_data.pkl")
        self.storage_path = storage_path
        self.index_name = "rice_disease_knowledge"
        self.vectors = []
        self.metadata = []
        self.load_data()
    
    def load_data(self):
        """Load existing vector data from disk"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'rb') as f:
                    data = pickle.load(f)
                    self.vectors = data.get('vectors', [])
                    self.metadata = data.get('metadata', [])
                print(f"✅ Loaded {len(self.vectors)} vectors from local storage")
            except Exception as e:
                print(f"⚠️ Could not load existing data: {e}")
                self.vectors = []
                self.metadata = []
    
    def save_data(self):
        """Save vector data to disk"""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            data = {
                'vectors': self.vectors,
                'metadata': self.metadata
            }
            with open(self.storage_path, 'wb') as f:
                pickle.dump(data, f)
            print(f"✅ Saved {len(self.vectors)} vectors to local storage")
            return True
        except Exception as e:
            print(f"❌ Error saving data: {e}")
            return False
    
    def check_connection(self) -> bool:
        """Always returns True for local storage"""
        return True
    
    def create_index(self) -> bool:
        """Initialize local index (always succeeds)"""
        print(f"✅ Local vector index '{self.index_name}' ready")
        return True
    
    def index_document(self, doc_id: str, embedding: List[float], metadata: Dict) -> bool:
        """Add document to local index"""
        try:
            # Check if document already exists
            for i, meta in enumerate(self.metadata):
                if meta.get('id') == doc_id:
                    # Update existing document
                    self.vectors[i] = embedding
                    self.metadata[i] = {**metadata, 'id': doc_id}
                    return True
            
            # Add new document
            self.vectors.append(embedding)
            self.metadata.append({**metadata, 'id': doc_id})
            return True
            
        except Exception as e:
            print(f"❌ Error indexing document {doc_id}: {e}")
            return False
    
    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict]:
        """Search for similar vectors using cosine similarity"""
        try:
            if not self.vectors:
                return []
            
            # Convert to numpy arrays for efficient computation
            query_vec = np.array(query_vector)
            stored_vecs = np.array(self.vectors)
            
            # Calculate cosine similarities
            similarities = []
            for i, vec in enumerate(stored_vecs):
                # Cosine similarity = dot product / (magnitude1 * magnitude2)
                dot_product = np.dot(query_vec, vec)
                magnitude1 = np.linalg.norm(query_vec)
                magnitude2 = np.linalg.norm(vec)
                
                if magnitude1 > 0 and magnitude2 > 0:
                    similarity = dot_product / (magnitude1 * magnitude2)
                    similarities.append({
                        'index': i,
                        'score': float(similarity),
                        'metadata': self.metadata[i]
                    })
            
            # Sort by similarity score (descending)
            similarities.sort(key=lambda x: x['score'], reverse=True)
            
            # Return top_k results in Endee-compatible format
            results = []
            for sim in similarities[:top_k]:
                results.append({
                    'score': sim['score'],
                    'metadata': sim['metadata']
                })
            
            return results
            
        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []

def ingest_knowledge_local():
    """Ingest knowledge using local vector store"""
    print("🚀 Starting Rice Disease Knowledge Base Ingestion (Local Mode)")
    
    # Initialize local vector store
    store = LocalVectorStore()
    
    print("✅ Local vector store initialized")
    
    # Create index
    print(f"📁 Creating local index '{store.index_name}'...")
    if not store.create_index():
        print("❌ Failed to create local index")
        return False
    
    # Load knowledge base files
    print("📚 Loading knowledge base files...")
    knowledge_path = os.path.join(os.path.dirname(__file__), "..", "knowledge_base")
    records = load_text_files(knowledge_path)
    print(f"📋 Found {len(records)} knowledge documents")
    
    # Process and index each document
    print("🔄 Generating embeddings and indexing documents...")
    indexed_count = 0
    failed_count = 0
    
    for record in records:
        try:
            # Generate embedding for the text
            embedding = generate_embedding(record["text"])
            
            # Prepare metadata
            metadata = {
                "category": record["category"],
                "disease": record["disease"],
                "text": record["text"][:500],  # Truncate for storage efficiency
                "full_text": record["text"]
            }
            
            # Index the document
            success = store.index_document(record["id"], embedding, metadata)
            
            if success:
                indexed_count += 1
                print(f"✅ Indexed: {record['id']}")
            else:
                failed_count += 1
                print(f"❌ Failed to index: {record['id']}")
                
        except Exception as e:
            failed_count += 1
            print(f"❌ Error processing {record['id']}: {e}")
    
    # Save to disk
    if indexed_count > 0:
        store.save_data()
    
    print(f"\n📊 Ingestion Summary:")
    print(f"   ✅ Successfully indexed: {indexed_count}")
    print(f"   ❌ Failed: {failed_count}")
    print(f"   📈 Success rate: {indexed_count/(indexed_count + failed_count)*100:.1f}%")
    
    # Test search functionality
    print("\n🔍 Testing search functionality...")
    test_query = "brown spots on rice leaves"
    test_embedding = generate_embedding(test_query)
    results = store.search(test_embedding, top_k=3)
    
    if results:
        print(f"✅ Search test successful! Found {len(results)} relevant documents for '{test_query}':")
        for i, result in enumerate(results[:3], 1):
            metadata = result.get("metadata", {})
            score = result.get("score", 0)
            print(f"   {i}. {metadata.get('disease', 'Unknown')} ({metadata.get('category', 'Unknown')}) - Score: {score:.3f}")
    else:
        print("❌ Search test failed")
    
    return indexed_count > 0

if __name__ == "__main__":
    success = ingest_knowledge_local()
    if success:
        print("\n🎉 Local knowledge base ingestion completed successfully!")
        print("💡 You can now use vector search in your Flask backend (local mode)")
    else:
        print("\n💥 Local knowledge base ingestion failed!")
        sys.exit(1)