#!/usr/bin/env python3
"""
Flask Backend for Rice Disease Detection
Loads the trained H5 model and provides /predict endpoint
"""

import os
import json
import numpy as np
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
from PIL import Image
import io
import base64
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from embeddings.generate_embeddings import generate_embedding

app = Flask(__name__)
CORS(app)  # Enable CORS for Flutter app

# Global variables
model = None
class_names = None

# Endee configuration
ENDEE_BASE_URL = "http://localhost:8080"
ENDEE_INDEX_NAME = "rice_disease_knowledge"

def load_model_and_classes():
    """Load the trained model and class names"""
    global model, class_names
    
    try:
        # Force TensorFlow to use CPU only first
        import tensorflow as tf
        tf.config.set_visible_devices([], 'GPU')
        
        # Debug: Check current directory and files
        current_dir = os.getcwd()
        files = os.listdir(current_dir)
        print(f"📁 Current directory: {current_dir}")
        print(f"📋 Files in directory: {files}")
        
        # Check model file specifically
        model_path = 'rice_emergency_model.h5'
        if os.path.exists(model_path):
            model_size = os.path.getsize(model_path)
            print(f"📦 Model file size: {model_size} bytes")
        
        # Load the H5 model with compatibility handling
        if os.path.exists(model_path):
            print(f"📥 Loading model from: {model_path}")
            try:
                # Try loading with compile=False to avoid version issues
                model = tf.keras.models.load_model(model_path, compile=False)
                print("✅ Model loaded successfully (without compilation)!")
                
                # Recompile the model for our use
                model.compile(
                    optimizer='adam',
                    loss='categorical_crossentropy',
                    metrics=['accuracy']
                )
                print("✅ Model recompiled successfully!")
                
                # Print model summary
                model.summary()
            except Exception as model_error:
                print(f"❌ Error loading model: {model_error}")
                print("🔄 Trying alternative loading method...")
                try:
                    # Alternative: Load with custom objects
                    model = tf.keras.models.load_model(
                        model_path, 
                        custom_objects=None,
                        compile=False,
                        safe_mode=False
                    )
                    model.compile(
                        optimizer='adam',
                        loss='categorical_crossentropy',
                        metrics=['accuracy']
                    )
                    print("✅ Model loaded with alternative method!")
                except Exception as alt_error:
                    print(f"❌ Alternative loading failed: {alt_error}")
                    return False
        else:
            print(f"❌ Model file not found at: {model_path}")
            return False
        
        # Load class names
        class_names_path = 'class_names_emergency.json'
        if os.path.exists(class_names_path):
            with open(class_names_path, 'r') as f:
                class_names = json.load(f)
            print(f"✅ Class names loaded: {class_names}")
        else:
            print(f"❌ Class names file not found at: {class_names_path}")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        import traceback
        traceback.print_exc()
        return False

def preprocess_image(image_data):
    """Preprocess image for model input"""
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to model input size (224x224 for MobileNetV2)
        image = image.resize((224, 224))
        
        # Convert to numpy array and normalize
        image_array = np.array(image) / 255.0
        
        # Add batch dimension
        image_array = np.expand_dims(image_array, axis=0)
        
        return image_array
        
    except Exception as e:
        print(f"❌ Error preprocessing image: {e}")
        return None

def query_endee_knowledge(disease_name: str, top_k: int = 3) -> list:
    """Query Endee for relevant knowledge about a specific disease"""
    try:
        # Generate embedding for the disease query
        query_text = f"rice disease {disease_name} symptoms treatment information"
        query_embedding = generate_embedding(query_text)
        
        # Try Endee first, fallback to local vector store
        try:
            # Search Endee
            payload = {
                "vector": query_embedding,
                "top_k": top_k,
                "include_metadata": True
            }
            
            response = requests.post(
                f"{ENDEE_BASE_URL}/indexes/{ENDEE_INDEX_NAME}/search", 
                json=payload, 
                timeout=3
            )
            
            if response.status_code == 200:
                results = response.json().get("matches", [])
                # Extract and format the knowledge
                knowledge_items = []
                for result in results:
                    metadata = result.get("metadata", {})
                    knowledge_items.append({
                        "category": metadata.get("category", ""),
                        "disease": metadata.get("disease", ""),
                        "text": metadata.get("full_text", metadata.get("text", "")),
                        "relevance_score": result.get("score", 0)
                    })
                return knowledge_items
        except:
            pass
        
        # Fallback to local vector store
        from endee.local_vector_store import LocalVectorStore
        store = LocalVectorStore()
        results = store.search(query_embedding, top_k)
        
        knowledge_items = []
        for result in results:
            metadata = result.get("metadata", {})
            knowledge_items.append({
                "category": metadata.get("category", ""),
                "disease": metadata.get("disease", ""),
                "text": metadata.get("full_text", metadata.get("text", "")),
                "relevance_score": result.get("score", 0)
            })
        
        return knowledge_items
            
    except Exception as e:
        print(f"❌ Error querying vector knowledge: {e}")
        return []

def semantic_search(query: str, top_k: int = 5) -> list:
    """Perform semantic search on the knowledge base"""
    try:
        # Generate embedding for the search query
        query_embedding = generate_embedding(query)
        
        # Try Endee first, fallback to local vector store
        try:
            # Search Endee
            payload = {
                "vector": query_embedding,
                "top_k": top_k,
                "include_metadata": True
            }
            
            response = requests.post(
                f"{ENDEE_BASE_URL}/indexes/{ENDEE_INDEX_NAME}/search", 
                json=payload, 
                timeout=3
            )
            
            if response.status_code == 200:
                results = response.json().get("matches", [])
                return results
        except:
            pass
            
        # Fallback to local vector store
        from endee.local_vector_store import LocalVectorStore
        store = LocalVectorStore()
        results = store.search(query_embedding, top_k)
        return results
            
    except Exception as e:
        print(f"❌ Error in semantic search: {e}")
        return []

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Rice Disease Detection API is running',
        'model_loaded': model is not None,
        'classes_loaded': class_names is not None,
        'num_classes': len(class_names) if class_names else 0
    })

@app.route('/predict', methods=['POST'])
def predict():
    """Predict rice disease from image"""
    global model, class_names
    
    try:
        # Check if model is loaded, if not try to load it
        if model is None or class_names is None:
            print("🔄 Model not loaded, attempting to load now...")
            success = load_model_and_classes()
            if not success:
                return jsonify({
                    'error': 'Model not loaded',
                    'message': 'Failed to load model and classes'
                }), 500
        
        # Get JSON data
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({
                'error': 'No image data provided',
                'message': 'Please send image as base64 in JSON body'
            }), 400
        
        # Preprocess image
        print("🖼️ Preprocessing image...")
        image_array = preprocess_image(data['image'])
        if image_array is None:
            return jsonify({
                'error': 'Invalid image data',
                'message': 'Could not process the image'
            }), 400
        print(f"✅ Image preprocessed - shape: {image_array.shape}")
        
        # Make prediction with debugging
        print("🔮 Starting model prediction...")
        try:
            # Use predict with explicit batch size and verbose=0 to avoid hanging
            predictions = model.predict(image_array, batch_size=1, verbose=0)
            print("✅ Prediction completed successfully!")
        except Exception as pred_error:
            print(f"❌ Prediction failed: {pred_error}")
            # Try alternative prediction method
            print("🔄 Trying alternative prediction method...")
            predictions = model(image_array, training=False)
            print("✅ Alternative prediction successful!")
        
        # Get top prediction
        predicted_class_index = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_index])
        predicted_disease = class_names[predicted_class_index]
        
        # Get all predictions for debugging
        all_predictions = []
        for i, class_name in enumerate(class_names):
            all_predictions.append({
                'disease': class_name,
                'confidence': float(predictions[0][i])
            })
        
        # Sort by confidence
        all_predictions.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Disease information (static fallback)
        disease_info = get_disease_info(predicted_disease)
        
        # Query Endee for enhanced knowledge
        endee_knowledge = query_endee_knowledge(predicted_disease, top_k=5)
        
        # Combine static and vector search results
        enhanced_info = enhance_disease_info(disease_info, endee_knowledge)
        
        return jsonify({
            'success': True,
            'predicted_disease': predicted_disease,
            'confidence': confidence,
            'formatted_name': format_disease_name(predicted_disease),
            'description': enhanced_info['description'],
            'symptoms': enhanced_info['symptoms'],
            'treatments': enhanced_info['treatments'],
            'severity': enhanced_info['severity'],
            'all_predictions': all_predictions[:3],  # Top 3 predictions
            'vector_search_results': len(endee_knowledge),
            'knowledge_source': 'vector_enhanced' if endee_knowledge else 'static'
        })
        
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500

@app.route('/semantic-search', methods=['POST'])
def semantic_search_endpoint():
    """Semantic search endpoint for rice disease knowledge"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                'error': 'No query provided',
                'message': 'Please send a search query in JSON body'
            }), 400
        
        query = data['query']
        top_k = data.get('top_k', 5)
        
        # Perform semantic search
        results = semantic_search(query, top_k)
        
        if not results:
            return jsonify({
                'success': True,
                'query': query,
                'results': [],
                'message': 'No relevant results found'
            })
        
        # Format results for response
        formatted_results = []
        for result in results:
            metadata = result.get('metadata', {})
            formatted_results.append({
                'disease': metadata.get('disease', ''),
                'category': metadata.get('category', ''),
                'text': metadata.get('text', ''),
                'relevance_score': result.get('score', 0),
                'full_text': metadata.get('full_text', metadata.get('text', ''))
            })
        
        return jsonify({
            'success': True,
            'query': query,
            'results': formatted_results,
            'total_results': len(formatted_results)
        })
        
    except Exception as e:
        print(f"❌ Semantic search error: {e}")
        return jsonify({
            'error': 'Search failed',
            'message': str(e)
        }), 500

@app.route('/get-advice', methods=['POST'])
def get_advice_endpoint():
    """RAG endpoint that provides comprehensive advice based on user query"""
    try:
        data = request.get_json()
        
        if not data or 'question' not in data:
            return jsonify({
                'error': 'No question provided',
                'message': 'Please send a question in JSON body'
            }), 400
        
        question = data['question']
        
        # Perform semantic search to find relevant knowledge
        relevant_docs = semantic_search(question, top_k=5)
        
        if not relevant_docs:
            return jsonify({
                'success': True,
                'question': question,
                'advice': 'I don\'t have specific information about that. Please consult an agricultural expert.',
                'sources': [],
                'confidence': 'low'
            })
        
        # Compile advice from relevant documents
        advice_parts = []
        sources = []
        
        for doc in relevant_docs:
            metadata = doc.get('metadata', {})
            text = metadata.get('full_text', metadata.get('text', ''))
            disease = metadata.get('disease', '')
            category = metadata.get('category', '')
            score = doc.get('score', 0)
            
            if text and score > 0.3:  # Only include if relevance is reasonable
                advice_parts.append(f"**{category.title()} - {disease.replace('_', ' ').title()}**: {text}")
                sources.append({
                    'disease': disease,
                    'category': category,
                    'relevance_score': score
                })
        
        # Compile final advice
        if advice_parts:
            advice = f"Based on the rice disease knowledge base, here's what I found:\n\n" + "\n\n".join(advice_parts)
            confidence = 'high' if len(sources) >= 3 else 'medium'
        else:
            advice = "I found some potentially relevant information, but it may not directly answer your question. Please consult an agricultural expert for specific advice."
            confidence = 'low'
        
        return jsonify({
            'success': True,
            'question': question,
            'advice': advice,
            'sources': sources,
            'confidence': confidence,
            'total_sources': len(sources)
        })
        
    except Exception as e:
        print(f"❌ Get advice error: {e}")
        return jsonify({
            'error': 'Advice generation failed',
            'message': str(e)
        }), 500

def enhance_disease_info(static_info: dict, endee_knowledge: list) -> dict:
    """Enhance static disease information with Endee vector search results"""
    if not endee_knowledge:
        return static_info
    
    # Group knowledge by category
    symptoms_knowledge = []
    treatments_knowledge = []
    disease_knowledge = []
    
    for item in endee_knowledge:
        category = item.get('category', '')
        text = item.get('text', '')
        if category == 'symptoms' and text:
            symptoms_knowledge.append(text)
        elif category == 'treatments' and text:
            treatments_knowledge.append(text)
        elif category == 'diseases' and text:
            disease_knowledge.append(text)
    
    # Enhance the static information
    enhanced_info = static_info.copy()
    
    # Use vector search description if available
    if disease_knowledge:
        enhanced_info['description'] = disease_knowledge[0]
    
    # Enhance symptoms with vector search results
    if symptoms_knowledge:
        enhanced_info['symptoms'] = symptoms_knowledge[0].split('\n')
    
    # Enhance treatments with vector search results  
    if treatments_knowledge:
        enhanced_info['treatments'] = treatments_knowledge[0].split('\n')
    
    return enhanced_info

def format_disease_name(disease_name):
    """Convert snake_case to Title Case"""
    return disease_name.replace('_', ' ').title()

def get_disease_info(disease):
    """Get comprehensive disease information"""
    disease_data = {
        'healthy': {
            'description': 'No significant disease symptoms detected. The rice plant appears to be in good health with normal leaf coloration and structure.',
            'symptoms': ['Uniform green coloration', 'No lesions or spots', 'Normal leaf texture and shape'],
            'treatments': ['Maintain good field hygiene', 'Continue regular monitoring', 'Follow balanced fertilization'],
            'severity': 'None'
        },
        'bacterial_leaf_blight': {
            'description': 'Caused by Xanthomonas oryzae pv. oryzae, this is one of the most destructive diseases of rice.',
            'symptoms': ['Water-soaked lesions along leaf margins', 'Yellow to white stripes', 'Bacterial ooze visible'],
            'treatments': ['Use resistant varieties', 'Balanced nitrogen fertilization', 'Improve field drainage'],
            'severity': 'High'
        },
        'brown_spot': {
            'description': 'Fungal disease caused by Bipolaris oryzae, resulting in brown lesions and reduced plant vigor.',
            'symptoms': ['Small circular brown spots', 'Dark brown center with yellow halo', 'Premature senescence'],
            'treatments': ['Improve soil fertility', 'Use certified seeds', 'Apply potassium fertilizer'],
            'severity': 'Medium'
        },
        'leaf_blast': {
            'description': 'Caused by Magnaporthe oryzae, one of the most serious diseases of rice worldwide.',
            'symptoms': ['Diamond-shaped lesions', 'Gray centers with brown borders', 'Yellow halos around lesions'],
            'treatments': ['Use blast-resistant varieties', 'Apply silicon fertilizer', 'Fungicide sprays'],
            'severity': 'High'
        },
        'leaf_scald': {
            'description': 'Fungal disease caused by Gerlachia oryzae, characterized by large zonate lesions.',
            'symptoms': ['Large lesions with concentric rings', 'Distinct reddish-brown margins', 'Straw-colored centers'],
            'treatments': ['Use resistant varieties', 'Improve drainage', 'Apply fungicides'],
            'severity': 'Medium'
        },
        'leaf_smut': {
            'description': 'Fungal infection caused by Entyloma oryzae, forming black spots on leaves.',
            'symptoms': ['Small black powdery spots', 'Spots release spores when disturbed', 'Upper leaf surface affected'],
            'treatments': ['Use disease-free seeds', 'Fungicide seed treatment', 'Remove infected debris'],
            'severity': 'Low'
        },
        'not_a_rice_leaf': {
            'description': 'The image does not appear to be a rice leaf. Please capture rice plant leaves for diagnosis.',
            'symptoms': ['Non-rice plant characteristics', 'Different leaf structure', 'Incorrect image type'],
            'treatments': ['Capture rice leaf images', 'Ensure proper lighting', 'Focus on rice plants'],
            'severity': 'N/A'
        },
        'rice_hispa': {
            'description': 'Damage caused by rice hispa beetle, creating characteristic scraping marks on leaves.',
            'symptoms': ['Parallel white streaks', 'Scraping marks between veins', 'Silvery appearance'],
            'treatments': ['Use pheromone traps', 'Apply neem-based insecticides', 'Remove affected leaves'],
            'severity': 'Medium'
        },
        'sheath_blight': {
            'description': 'Caused by Rhizoctonia solani, affects leaf sheaths and spreads rapidly under humid conditions.',
            'symptoms': ['Oval lesions on sheaths', 'Grayish-white centers', 'Dark brown margins'],
            'treatments': ['Use resistant varieties', 'Improve drainage', 'Apply fungicides'],
            'severity': 'High'
        }
    }
    
    return disease_data.get(disease, {
        'description': 'Disease information not available.',
        'symptoms': ['Unknown symptoms'],
        'treatments': ['Consult agricultural expert'],
        'severity': 'Unknown'
    })

# Load model and classes on module import (for Gunicorn)
print("🚀 Initializing Rice Disease Detection API...")

try:
    # Set TensorFlow to use CPU only and optimize for container
    import tensorflow as tf
    tf.config.set_visible_devices([], 'GPU')  # Disable GPU for Cloud Run
    
    # Additional TensorFlow optimizations for Cloud Run
    tf.config.threading.set_inter_op_parallelism_threads(1)
    tf.config.threading.set_intra_op_parallelism_threads(1)
    
    print("🔧 TensorFlow configured for CPU-only execution with thread limits")

    success = load_model_and_classes()
    if not success:
        print("❌ CRITICAL: Model loading failed during startup!")
        print("🔄 Will retry model loading on first request...")
    else:
        print("✅ Model and classes loaded successfully during startup!")
        
except Exception as e:
    print(f"❌ Error during initialization: {e}")
    print("🔄 Will attempt to load model on first request...")

if __name__ == '__main__':
    print("🚀 Starting Rice Disease Detection API in development mode...")
    
    # Use environment port for deployment (Cloud Run uses PORT env var)
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_ENV', 'development') == 'development'
    
    print(f"🌐 Starting server on port {port}")
    print(f"🔧 Debug mode: {debug_mode}")
    
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
else:
    # When running with Gunicorn, ensure we're in production mode
    print("🚀 Starting Rice Disease Detection API with Gunicorn...")
    print("🔄 Will attempt to load model on first request...")