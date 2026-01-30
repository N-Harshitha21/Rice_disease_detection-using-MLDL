# 🔧 Cloud Run Model Loading - Complete Troubleshooting Guide

## 🚨 Current Status
The model is still not loading properly in Cloud Run. Here's the comprehensive fix.

## 🎯 Root Cause Analysis

### The Real Problem
The issue is likely one of these:
1. **Gunicorn preloading conflicts** with TensorFlow initialization
2. **File permissions** in the container
3. **Memory pressure** during startup
4. **TensorFlow version conflicts** in the container

## 🛠️ Complete Fix Strategy

### Option 1: Simple Fix - Disable Preloading
```bash
# Quick fix: Deploy without preloading
cd backend
gcloud run deploy rice-disease-api \
    --source . \
    --memory 4Gi \
    --cpu 2 \
    --timeout 600 \
    --set-env-vars "GUNICORN_CMD_ARGS=--workers 1 --threads 8 --timeout 0 --bind :8080 --worker-class gthread"
```

### Option 2: Enhanced Dockerfile
Create `Dockerfile.fixed`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy and install requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py rice_emergency_model.h5 class_names_emergency.json ./

# Set proper permissions
RUN chmod 644 rice_emergency_model.h5 class_names_emergency.json

# Environment variables
ENV PORT=8080 FLASK_ENV=production TF_CPP_MIN_LOG_LEVEL=2
ENV PYTHONUNBUFFERED=1 TF_ENABLE_ONEDNN_OPTS=0

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080

# Run without preloading to avoid TF conflicts
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
```

### Option 3: Alternative Startup Script
Create `startup.py`:
```python
#!/usr/bin/env python3
import os
import time
from app import app, load_model_and_classes

def main():
    print("🚀 Starting with delayed model loading...")
    
    # Start the app in a thread
    from threading import Thread
    
    def load_models_delayed():
        time.sleep(5)  # Wait for app to start
        print("🔄 Loading models after startup...")
        success = load_model_and_classes()
        if success:
            print("✅ Models loaded successfully!")
        else:
            print("❌ Model loading failed!")
    
    # Start model loading in background
    Thread(target=load_models_delayed, daemon=True).start()
    
    # Start the Flask app
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, threaded=True)

if __name__ == '__main__':
    main()
```

## 🚀 Recommended Immediate Action

### Try the Simple Fix First
```bash
cd backend

# Deploy with modified Gunicorn settings
gcloud run deploy rice-disease-api \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 4Gi \
    --cpu 2 \
    --timeout 600 \
    --cpu-boost \
    --set-env-vars "TF_CPP_MIN_LOG_LEVEL=2,TF_ENABLE_ONEDNN_OPTS=0" \
    --update-env-vars "GUNICORN_CMD_ARGS=--workers 1 --threads 8 --timeout 0 --bind :8080"
```

### Test After Each Attempt
```bash
# Wait for deployment
sleep 60

# Test the API
python test_deployed_api.py

# Check specific logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=rice-disease-api" --limit=20 --format="value(textPayload)"
```

## 🔍 Debugging Commands

### Check Container Contents
```bash
# Get the latest revision
gcloud run revisions list --service=rice-disease-api --region=us-central1

# Check the container
gcloud run services describe rice-disease-api --region=us-central1
```

### Manual Model Test
```bash
# Test model loading locally to ensure it works
cd backend
python -c "
import tensorflow as tf
tf.config.set_visible_devices([], 'GPU')
model = tf.keras.models.load_model('rice_emergency_model.h5', compile=False)
print('✅ Model loads locally')
"
```

## 🎯 If All Else Fails

### Alternative: Use Cloud Functions
Consider deploying as a Cloud Function instead:
```bash
# Deploy as Cloud Function (more reliable for ML models)
gcloud functions deploy rice-disease-predict \
    --runtime python39 \
    --trigger-http \
    --allow-unauthenticated \
    --memory 4GB \
    --timeout 540s
```

### Or: Use Cloud Run with Cloud Build
```bash
# Build container separately
gcloud builds submit --tag gcr.io/rice-disease-detection-app/rice-api .
gcloud run deploy --image gcr.io/rice-disease-detection-app/rice-api --memory 4Gi
```

## ✅ Success Indicators

When fixed, you should see:
1. Health endpoint returns `model_loaded: true`
2. Prediction endpoint returns successful classifications
3. Logs show "✅ Model loaded successfully"

The key is eliminating the Gunicorn preloading conflict with TensorFlow initialization!