# Rice Disease Detection Backend

Flask API backend for the Rice Disease Detection mobile app.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Copy model files:**
   - Place `rice_emergency_model.h5` in the parent directory
   - Place `class_names_emergency.json` in the parent directory

3. **Run the server:**
   ```bash
   python app.py
   ```

## API Endpoints

### Health Check
- **GET** `/`
- Returns server status and model information

### Predict Disease
- **POST** `/predict`
- **Body:** JSON with base64 encoded image
- **Response:** Disease prediction with confidence, symptoms, and treatments

## Example Request

```json
{
  "image": "base64_encoded_image_data"
}
```

## Example Response

```json
{
  "success": true,
  "predicted_disease": "leaf_blast",
  "confidence": 0.85,
  "formatted_name": "Leaf Blast",
  "description": "Caused by Magnaporthe oryzae...",
  "symptoms": ["Diamond-shaped lesions", "Gray centers..."],
  "treatments": ["Use blast-resistant varieties", "Apply silicon..."],
  "severity": "High"
}
```