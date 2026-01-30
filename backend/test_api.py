#!/usr/bin/env python3
"""
Test script for the Rice Disease Detection API
"""

import requests
import base64
import json
from PIL import Image
import io

def create_test_image():
    """Create a simple test image"""
    # Create a simple green image (simulating healthy rice leaf)
    img = Image.new('RGB', (224, 224), color=(50, 150, 50))
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return img_str

def test_health_check():
    """Test the health check endpoint"""
    try:
        print("🔄 Testing health check endpoint...")
        response = requests.get('http://localhost:5000/')
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Health check successful!")
            print(f"   Status: {data.get('status')}")
            print(f"   Model loaded: {data.get('model_loaded')}")
            print(f"   Classes loaded: {data.get('classes_loaded')}")
            print(f"   Number of classes: {data.get('num_classes')}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Is it running on localhost:5000?")
        return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_prediction():
    """Test the prediction endpoint"""
    try:
        print("\n🔄 Testing prediction endpoint...")
        
        # Create test image
        test_image = create_test_image()
        
        # Prepare request
        payload = {
            "image": test_image
        }
        
        # Make request
        response = requests.post(
            'http://localhost:5000/predict',
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Prediction successful!")
            print(f"   Predicted disease: {data.get('predicted_disease')}")
            print(f"   Formatted name: {data.get('formatted_name')}")
            print(f"   Confidence: {data.get('confidence', 0):.2%}")
            print(f"   Severity: {data.get('severity')}")
            print(f"   Description: {data.get('description', '')[:100]}...")
            return True
        else:
            print(f"❌ Prediction failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Prediction test error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Rice Disease Detection API\n")
    
    # Test health check
    health_ok = test_health_check()
    
    if health_ok:
        # Test prediction
        prediction_ok = test_prediction()
        
        if prediction_ok:
            print("\n🎉 All tests passed! API is working correctly.")
        else:
            print("\n💥 Prediction test failed.")
    else:
        print("\n💥 Health check failed. Cannot proceed with prediction test.")
        print("   Make sure the Flask server is running: python app.py")