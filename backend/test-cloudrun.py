#!/usr/bin/env python3
"""
Test script for Cloud Run deployed Rice Disease Detection API
"""

import requests
import base64
import json
import sys
from PIL import Image
import io

def create_test_image():
    """Create a test image for prediction"""
    # Create a simple green image (simulating healthy rice leaf)
    img = Image.new('RGB', (224, 224), color=(50, 150, 50))
    
    # Add some variation to make it more realistic
    pixels = img.load()
    for x in range(224):
        for y in range(224):
            # Add slight variation in green tones
            green_base = 150
            variation = (x + y) % 30 - 15
            new_green = max(0, min(255, green_base + variation))
            pixels[x, y] = (40, new_green, 40)
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=95)
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return img_str

def test_cloud_run_api(service_url):
    """Test the deployed Cloud Run API"""
    print(f"🧪 Testing Cloud Run API: {service_url}\n")
    
    # Remove trailing slash
    base_url = service_url.rstrip('/')
    
    # 1. Health check
    print("1. 🔄 Testing health endpoint...")
    try:
        response = requests.get(f'{base_url}/', timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Health check passed")
            print(f"   📊 Model: {data['model_loaded']}, Classes: {data['num_classes']}")
            print(f"   🏥 Status: {data['status']}")
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return False
    
    # 2. Test prediction
    print(f"\n2. 🔄 Testing prediction endpoint...")
    try:
        test_image = create_test_image()
        
        response = requests.post(
            f'{base_url}/predict',
            json={'image': test_image},
            headers={'Content-Type': 'application/json'},
            timeout=60  # Longer timeout for prediction
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   ✅ Prediction successful!")
                print(f"   🦠 Disease: {data['formatted_name']}")
                print(f"   📊 Confidence: {data['confidence']:.1%}")
                print(f"   🚨 Severity: {data['severity']}")
                print(f"   📋 Symptoms: {len(data['symptoms'])} listed")
                print(f"   💊 Treatments: {len(data['treatments'])} listed")
                
                # Show first few symptoms and treatments
                if data['symptoms']:
                    print(f"   📝 First symptom: {data['symptoms'][0]}")
                if data['treatments']:
                    print(f"   🔧 First treatment: {data['treatments'][0]}")
                    
            else:
                print(f"   ❌ Prediction failed: {data}")
                return False
        else:
            print(f"   ❌ Prediction request failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Prediction error: {e}")
        return False
    
    # 3. Test performance
    print(f"\n3. 🔄 Testing performance...")
    try:
        import time
        test_image = create_test_image()
        
        times = []
        for i in range(3):
            start_time = time.time()
            response = requests.post(
                f'{base_url}/predict',
                json={'image': test_image},
                headers={'Content-Type': 'application/json'},
                timeout=60
            )
            end_time = time.time()
            
            if response.status_code == 200:
                times.append(end_time - start_time)
                print(f"   Request {i+1}: {end_time - start_time:.2f}s")
        
        if times:
            avg_time = sum(times) / len(times)
            print(f"   📊 Average response time: {avg_time:.2f}s")
            if avg_time < 10.0:
                print("   ✅ Performance good (< 10s)")
            else:
                print("   ⚠️ Performance could be improved")
                
    except Exception as e:
        print(f"   ❌ Performance test error: {e}")
    
    print(f"\n🎉 Cloud Run API test completed successfully!")
    print(f"🌐 Your API is ready at: {base_url}")
    print(f"\n📱 Update your Flutter app with this URL:")
    print(f"static const String _deployedUrl = '{base_url}';")
    
    return True

def main():
    if len(sys.argv) != 2:
        print("Usage: python test-cloudrun.py <SERVICE_URL>")
        print("Example: python test-cloudrun.py https://rice-disease-api-xxx-uc.a.run.app")
        sys.exit(1)
    
    service_url = sys.argv[1]
    success = test_cloud_run_api(service_url)
    
    if not success:
        print("\n💥 Some tests failed. Please check the deployment.")
        sys.exit(1)

if __name__ == "__main__":
    main()