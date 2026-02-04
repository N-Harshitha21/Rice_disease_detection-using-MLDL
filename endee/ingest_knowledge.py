#!/usr/bin/env python3
"""
Vector Ingestion Script for Rice Disease Knowledge Base
Converts disease text files to embeddings and stores them in Endee vector database
"""
import os
import sys
import json
import requests
from typing import List, Dict
from sentence_transformers import SentenceTransformer

# Add parent directory to path to import embeddings module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from embeddings.generate_embeddings import load_text_files, generate_embedding

class EndeeClient:
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
        self.index_name = "rice_disease_knowledge"
        
    def check_connection(self) -> bool:
        """Check if Endee is running and accessible"""
        try:
            response = requests.get(f"{self.base_url}/api/v1/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def create_index(self) -> bool:
        """Create a new index in Endee"""
        try:
            # First check if index already exists
            response = requests.get(f"{self.base_url}/api/v1/indexes", timeout=5)
            if response.status_code == 200:
                try:
                    indexes = response.json()
                    if any(idx.get('name') == self.index_name for idx in indexes):
                        print(f"ℹ️ Index '{self.index_name}' already exists")
                        return True
                except:
                    pass
            
            payload = {
                "name": self.index_name,
                "dimension": 384,  # all-MiniLM-L6-v2 produces 384-dimensional vectors
                "metric": "cosine"
            }
            response = requests.post(f"{self.base_url}/api/v1/indexes", json=payload)
            if response.status_code in [200, 201]:
                print(f"✅ Index '{self.index_name}' created successfully")
                return True
            elif response.status_code == 409:  # Index already exists
                print(f"ℹ️ Index '{self.index_name}' already exists")
                return True
            else:
                print(f"❌ Failed to create index: {response.status_code} - {response.text}")
                # Let's try alternative approaches
                return self.try_alternative_index_creation()
        except Exception as e:
            print(f"❌ Error creating index: {e}")
            return self.try_alternative_index_creation()
    
    def try_alternative_index_creation(self) -> bool:
        """Try alternative ways to create/use the index"""
        print("🔄 Trying alternative index creation methods...")
        
        # Method 1: Check if we can use a default index
        try:
            response = requests.get(f"{self.base_url}/api/v1/status", timeout=5)
            if response.status_code == 200:
                print("ℹ️ Endee is running, will proceed with indexing assuming index exists or will be auto-created")
                return True
        except:
            pass
            
        # Method 2: Skip index creation and try direct indexing (some vector DBs auto-create)
        print("ℹ️ Skipping explicit index creation - will attempt direct document indexing")
        return True
    
    def index_document(self, doc_id: str, embedding: List[float], metadata: Dict) -> bool:
        """Index a single document with its embedding and metadata"""
        try:
            payload = {
                "id": doc_id,
                "vector": embedding,
                "metadata": metadata
            }
            
            # Try different API endpoint patterns
            endpoints_to_try = [
                f"{self.base_url}/api/v1/indexes/{self.index_name}/documents",
                f"{self.base_url}/api/v1/documents",
                f"{self.base_url}/api/v1/index/{self.index_name}",
                f"{self.base_url}/indexes/{self.index_name}/documents"
            ]
            
            for endpoint in endpoints_to_try:
                try:
                    response = requests.post(endpoint, json=payload, timeout=10)
                    if response.status_code in [200, 201]:
                        return True
                    elif response.status_code != 404 and response.status_code != 405:
                        print(f"⚠️ Endpoint {endpoint} returned {response.status_code}: {response.text[:100]}")
                except Exception as endpoint_error:
                    continue
                    
            print(f"❌ Failed to index document {doc_id} - tried all endpoints")
            return False
            
        except Exception as e:
            print(f"❌ Error indexing document {doc_id}: {e}")
            return False
    
    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict]:
        """Search for similar documents using vector similarity"""
        try:
            payload = {
                "vector": query_vector,
                "top_k": top_k,
                "include_metadata": True
            }
            
            # Try different search endpoint patterns
            endpoints_to_try = [
                f"{self.base_url}/api/v1/indexes/{self.index_name}/search",
                f"{self.base_url}/api/v1/search",
                f"{self.base_url}/indexes/{self.index_name}/search"
            ]
            
            for endpoint in endpoints_to_try:
                try:
                    response = requests.post(endpoint, json=payload, timeout=10)
                    if response.status_code == 200:
                        result = response.json()
                        return result.get("matches", result.get("results", []))
                except Exception:
                    continue
                    
            print("❌ Failed to search - no working endpoint found")
            return []
            
        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []

def ingest_knowledge_base():
    """Main function to ingest rice disease knowledge into Endee"""
    print("🚀 Starting Rice Disease Knowledge Base Ingestion")
    
    # Initialize Endee client
    client = EndeeClient()
    
    # Check connection
    print("🔗 Checking Endee connection...")
    if not client.check_connection():
        print("❌ Cannot connect to Endee at http://localhost:8080")
        print("Please ensure Endee is running with: docker run -p 8080:8080 endee")
        return False
    
    print("✅ Connected to Endee successfully")
    
    # Create index
    print(f"📁 Creating index '{client.index_name}'...")
    if not client.create_index():
        print("❌ Failed to create index")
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
            success = client.index_document(record["id"], embedding, metadata)
            
            if success:
                indexed_count += 1
                print(f"✅ Indexed: {record['id']}")
            else:
                failed_count += 1
                print(f"❌ Failed to index: {record['id']}")
                
        except Exception as e:
            failed_count += 1
            print(f"❌ Error processing {record['id']}: {e}")
    
    print(f"\n📊 Ingestion Summary:")
    print(f"   ✅ Successfully indexed: {indexed_count}")
    print(f"   ❌ Failed: {failed_count}")
    print(f"   📈 Success rate: {indexed_count/(indexed_count + failed_count)*100:.1f}%")
    
    # Test search functionality
    print("\n🔍 Testing search functionality...")
    test_query = "brown spots on rice leaves"
    test_embedding = generate_embedding(test_query)
    results = client.search(test_embedding, top_k=3)
    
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
    success = ingest_knowledge_base()
    if success:
        print("\n🎉 Knowledge base ingestion completed successfully!")
        print("💡 You can now use vector search in your Flask backend")
    else:
        print("\n💥 Knowledge base ingestion failed!")
        sys.exit(1)