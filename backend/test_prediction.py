#!/usr/bin/env python3
"""
Simple prediction test with proper timeout handling
"""

import requests
import base64
import json
import time
from PIL import Image
import io

def create_test_image():
    """Create a simple test image"""
    img = Image.new('RGB', (224, 224), color=(50, 150, 50))
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    return base64.b64encode(buffer.getvalue()).decode()

def test_prediction():
    """Test the prediction endpoint with proper timeout"""
    url = "https://rice-disease-api-fofmykz7cq-uc.a.run.app"
    
    print("🧪 Testing Rice Disease Detection API")
    print("=" * 40)
    
    # Create test image
    print("📸 Creating test image...")
    test_image = create_test_image()
    
    # Test prediction with extended timeout
    print("🔄 Testing prediction (may take 1-2 minutes for first request)...")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{url}/predict",
            json={'image': test_image},
            headers={'Content-Type': 'application/json'},
            timeout=180  # 3 minutes timeout for first prediction
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️ Response time: {duration:.2f} seconds")
        print(f"📊 Status code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success: {result.get('success', False)}")
            
            if result.get('success'):
                print(f"🦠 Predicted disease: {result.get('formatted_name', 'Unknown')}")
                print(f"📈 Confidence: {result.get('confidence', 0):.1%}")
                print(f"🚨 Severity: {result.get('severity', 'Unknown')}")
                print(f"💊 Treatments available: {len(result.get('treatments', []))}")
                print("\n🎉 API is working correctly!")
                return True
            else:
                print(f"❌ Prediction unsuccessful: {result}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out - this suggests the model is taking too long to load")
        print("💡 Try again in a few minutes, or check Cloud Run logs")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_prediction()
    if success:
        print("\n🚀 Your API is ready for Flutter integration!")
    else:
        print("\n🔧 Check the troubleshooting guide for solutions")