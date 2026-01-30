#!/usr/bin/env python3
"""
Quick test script for the deployed API
"""

import requests
import base64
import json
from PIL import Image
import io

def create_test_image():
    """Create a simple test image"""
    img = Image.new('RGB', (224, 224), color=(50, 150, 50))
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    return base64.b64encode(buffer.getvalue()).decode()

def test_deployed_api():
    """Test the deployed API"""
    service_url = "https://rice-disease-api-fofmykz7cq-uc.a.run.app"
    
    print(f"🧪 Testing deployed API at: {service_url}")
    print("=" * 50)
    
    # Test health endpoint
    print("1. Health Check...")
    try:
        response = requests.get(f"{service_url}/", timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {data['status']}")
            print(f"   📊 Model loaded: {data['model_loaded']}")
            print(f"   📊 Classes: {data['num_classes']}")
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return False
    
    # Test prediction
    print("\n2. Prediction Test...")
    try:
        test_image = create_test_image()
        response = requests.post(
            f"{service_url}/predict",
            json={'image': test_image},
            timeout=120  # Increased timeout for first prediction (model loading)
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   ✅ Prediction successful!")
                print(f"   🦠 Disease: {data['formatted_name']}")
                print(f"   📊 Confidence: {data['confidence']:.1%}")
                print(f"   🚨 Severity: {data['severity']}")
            else:
                print(f"   ❌ Prediction failed: {data}")
                return False
        else:
            print(f"   ❌ Prediction request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Prediction error: {e}")
        return False
    
    print(f"\n🎉 API is working perfectly!")
    print(f"📱 Ready for Flutter app integration!")
    return True

if __name__ == "__main__":
    success = test_deployed_api()
    if not success:
        exit(1)