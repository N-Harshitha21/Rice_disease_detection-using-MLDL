# Rice Disease Detection App 🌾

A Flutter mobile application for detecting diseases in rice leaves using machine learning and vector search. This app combines CNN-based image classification with semantic search using Endee vector database to provide comprehensive disease detection, treatment recommendations, and expert knowledge retrieval.

## Features ✨

- **Image Capture & Selection**: Take photos with camera or select from gallery
- **AI-Powered Disease Detection**: Uses TensorFlow Lite for on-device inference
- **Vector-Enhanced Knowledge**: Semantic search using Endee vector database
- **RAG-Based Recommendations**: Retrieval-Augmented Generation for expert advice
- **Semantic Search**: Natural language queries for rice disease information
- **Disease Information**: Detailed descriptions, symptoms, and treatment recommendations
- **User-Friendly Interface**: Clean, intuitive design with Material Design
- **Hybrid Architecture**: Combines CNN predictions with vector search results

## Architecture Overview 🏗️

### Hybrid AI System
This application uses a **hybrid architecture** combining traditional CNN-based image classification with modern vector search capabilities:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Flutter App   │ -> │  Flask Backend   │ -> │ TensorFlow CNN  │
│                 │    │                  │    │ Image Classifier│
└─────────────────┘    │                  │    └─────────────────┘
                       │                  │    
                       │                  │    ┌─────────────────┐
                       │                  │ -> │ Endee Vector DB │
                       │                  │    │ Knowledge Base  │
                       └──────────────────┘    └─────────────────┘
```

### Endee Vector Database Integration

**Why Vector Search?**
- **Semantic Understanding**: Goes beyond keyword matching to understand meaning
- **Rich Knowledge Retrieval**: Finds relevant information even with different wording
- **Expert Knowledge Access**: Retrieves agricultural expertise from curated knowledge base
- **Enhanced Predictions**: Supplements CNN predictions with contextual information

**What's Stored in Endee:**
- **Disease Descriptions**: Comprehensive information about each rice disease
- **Symptom Patterns**: Detailed symptom descriptions with agricultural terminology
- **Treatment Guidelines**: Evidence-based treatment recommendations and practices
- **Agricultural Context**: Expert knowledge from agricultural extension materials

### Vector Search Workflow
1. **Ingestion**: Knowledge base texts are converted to 384-dimensional vectors using `sentence-transformers`
2. **Storage**: Vectors and metadata stored in Endee with cosine similarity indexing
3. **Query**: Disease predictions trigger semantic searches for relevant knowledge
4. **Retrieval**: Top-k most relevant documents retrieved based on vector similarity
5. **Enhancement**: CNN predictions enhanced with vector search results

## Supported Rice Diseases 🦠

1. **Healthy** - No disease detected
2. **Bacterial Leaf Blight** - Caused by Xanthomonas oryzae
3. **Brown Spot** - Fungal disease with brown lesions  
4. **Leaf Smut** - Fungal infection with black spots
5. **Leaf Blast** - Serious fungal disease
6. **Leaf Scald** - Fungal disease with zonate lesions
7. **Rice Hispa** - Insect damage patterns
8. **Sheath Blight** - Rhizoctonia solani infection

## Screenshots 📱

The app features:
- Home screen with image selection options
- Image preview and analysis interface
- Detailed results screen with disease information
- Treatment recommendations and symptoms

## Setup Instructions 🚀

### Prerequisites

**Mobile Development:**
- Flutter SDK (3.8.1 or higher)
- Dart SDK
- Android Studio / VS Code
- Android device or emulator

**Backend & Vector Database:**
- Python 3.8+ with pip
- Docker (for Endee vector database)
- WSL2 (recommended for Windows users)

### Installation

#### 1. Clone and Setup Mobile App
```bash
git clone <repository-url>
cd rice_disease_app
flutter pub get
```

#### 2. Setup Endee Vector Database
```bash
# Start Endee container
docker run -d -p 8080:8080 --name endee-vector-db endee:latest

# Verify Endee is running
curl http://localhost:8080/health
```

#### 3. Setup Backend and Knowledge Base
```bash
# Install Python dependencies
cd backend
pip install -r requirements.txt

# Install embedding dependencies  
pip install sentence-transformers

# Ingest knowledge base into Endee
cd ..
python endee/ingest_knowledge.py
```

#### 4. Start Backend Server
```bash
cd backend
python app.py
# Backend will be available at http://localhost:5000
```

#### 5. Run Flutter App
```bash
# Update API endpoint in lib/config/api_config.dart if needed
flutter run
```

### Verification Steps ✅

1. **Check Endee Status**:
   ```bash
   curl http://localhost:8080/health
   ```

2. **Verify Knowledge Ingestion**:
   ```bash
   curl -X POST http://localhost:8080/indexes/rice_disease_knowledge/search \
        -H "Content-Type: application/json" \
        -d '{"vector": [0.1, 0.2, ...], "top_k": 3}'
   ```

3. **Test Backend Endpoints**:
   ```bash
   # Health check
   curl http://localhost:5000/

   # Semantic search
   curl -X POST http://localhost:5000/semantic-search \
        -H "Content-Type: application/json" \
        -d '{"query": "brown spots on rice leaves"}'
   ```

## Project Structure 📁

```
lib/
├── main.dart                 # App entry point
├── models/
│   └── disease_result.dart   # Data model for detection results
├── screens/
│   ├── home_screen.dart      # Main screen with image selection
│   └── result_screen.dart    # Results display screen
├── services/
│   └── disease_detection_service.dart  # ML inference service
└── utils/
    └── image_utils.dart      # Image processing utilities

assets/
├── images/                   # Sample images (optional)
└── models/                   # TensorFlow Lite model location
```

## API Endpoints 🌐

### Image Analysis
- **POST /predict**: Analyze rice leaf image and get disease prediction
  ```json
  {
    "image": "base64_encoded_image_data"
  }
  ```

### Vector Search & RAG
- **POST /semantic-search**: Search knowledge base using natural language
  ```json
  {
    "query": "symptoms of brown spot disease",
    "top_k": 5
  }
  ```

- **POST /get-advice**: Get expert advice using RAG
  ```json
  {
    "question": "How to treat bacterial leaf blight?"
  }
  ```

### Health & Status
- **GET /**: Health check and system status

## Dependencies 📦

### Flutter App
- `flutter`: Framework
- `image_picker`: Camera and gallery access
- `image`: Image processing
- `tflite_flutter`: TensorFlow Lite inference
- `http`: Network requests
- `path_provider`: File system access
- `shared_preferences`: Local storage

### Backend
- `flask`: Web framework
- `tensorflow`: Machine learning
- `sentence-transformers`: Text embeddings
- `requests`: HTTP client
- `pillow`: Image processing
- `numpy`: Numerical computing

### Vector Database
- **Endee**: Vector database for semantic search
- **Embedding Model**: `all-MiniLM-L6-v2` (384 dimensions)
- **Similarity Metric**: Cosine similarity

## Model Requirements 🤖

The app expects a TensorFlow Lite model with:
- **Input**: 224x224x3 RGB images (normalized to 0-1)
- **Output**: Probability distribution over disease classes
- **Format**: `.tflite` file placed in `assets/models/model.tflite`

## Troubleshooting 🔧

### Common Issues

**Endee Connection Failed**:
```bash
# Check if Endee is running
docker ps | grep endee

# Restart Endee if needed
docker restart endee-vector-db

# Check logs
docker logs endee-vector-db
```

**Knowledge Base Not Indexed**:
```bash
# Re-run ingestion script
python endee/ingest_knowledge.py

# Check index exists
curl http://localhost:8080/indexes
```

**Backend Import Errors**:
```bash
# Install missing dependencies
pip install sentence-transformers requests flask-cors

# Check Python path
python -c "import sys; print(sys.path)"
```

**Vector Search Returns No Results**:
- Ensure knowledge base was ingested successfully
- Check Endee index contains documents
- Verify embedding model is working

## Building & Testing 🧪

```bash
# Test Flutter app
flutter test

# Analyze code
flutter analyze

# Test backend endpoints
python backend/test_api.py

# Build APK
flutter build apk

# Build for iOS  
flutter build ios
```

## Performance Considerations 📈

- **Embedding Generation**: Uses lightweight `all-MiniLM-L6-v2` model
- **Vector Similarity**: Cosine similarity for semantic matching
- **Caching**: Consider caching frequent queries in production
- **Batch Processing**: Process multiple images efficiently
- **Memory Usage**: Monitor TensorFlow memory consumption

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License 📄

This project is licensed under the MIT License - see the LICENSE file for details.

## Support 💬

For questions or support, please open an issue in the repository.

---

## Output Demonstration 📱

### 🔍 Semantic Search
See [Output Demo](docs/output_demo.md#-semantic-search-output) for complete demonstration.

**Query**: "brown spots on rice leaves" → **Result**: brown_spot (0.698 relevance)

This output demonstrates vector-based semantic retrieval using Endee.

### 🤖 RAG-Based Advice  
See [Output Demo](docs/output_demo.md#-rag-based-advice-output) for complete demonstration.

**Question**: "How should I treat bacterial leaf blight?" → **Result**: Comprehensive treatment advice

This shows retrieval-augmented generation using vector search results.

### 🧠 CNN + Vector Enhanced Prediction
See [Output Demo](docs/output_demo.md#-cnn--vector-enhanced-prediction) for complete demonstration.

**CNN**: 85.2% confidence → **Enhanced**: +3 vector results with symptoms & treatments

CNN predictions are enhanced with vector-retrieved disease knowledge.

## Technology Stack 💻

- **Frontend**: Flutter (Cross-platform mobile)
- **Backend**: Flask (Python web framework)  
- **ML Model**: TensorFlow/Keras (CNN for image classification)
- **Vector DB**: Endee (Semantic search and retrieval)
- **Embeddings**: Sentence-Transformers (Text vectorization)
- **Containerization**: Docker (Endee deployment)

## Future Enhancements 🚀

- [ ] **Real-time Chat**: Agricultural expert chat using RAG
- [ ] **Offline Vector Search**: Local vector database for offline use
- [ ] **Multi-language Support**: Localized agricultural knowledge
- [ ] **Image Segmentation**: Precise disease area identification
- [ ] **Weather Integration**: Environmental context for predictions
- [ ] **Community Knowledge**: Farmer-contributed observations

## Contributing 🤝

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Update documentation (especially for new vector search features)
6. Submit a pull request

### Development Guidelines
- Ensure Endee integration tests pass
- Update knowledge base when adding new diseases
- Follow Flutter and Python best practices
- Document new API endpoints

---

Built with ❤️ using Flutter, TensorFlow, and Endee Vector Search
