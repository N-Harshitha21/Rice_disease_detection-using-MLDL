#!/usr/bin/env python3
"""
Real-time deployment status checker
"""

import subprocess
import time
import json

def check_deployment_status():
    """Check the current deployment status"""
    try:
        print("🔍 Checking Cloud Run deployment status...")
        
        # Get service details
        result = subprocess.run([
            'gcloud', 'run', 'services', 'describe', 'rice-disease-api',
            '--platform', 'managed',
            '--region', 'us-central1',
            '--format', 'json'
        ], capture_output=True, text=True, check=True)
        
        service_info = json.loads(result.stdout)
        
        # Extract key information
        service_url = service_info['status']['url']
        ready_condition = None
        for condition in service_info['status']['conditions']:
            if condition['type'] == 'Ready':
                ready_condition = condition
                break
        
        print(f"🌐 Service URL: {service_url}")
        
        if ready_condition:
            status = ready_condition['status']
            if status == 'True':
                print("✅ Service is READY and receiving traffic")
            elif status == 'False':
                print(f"❌ Service is NOT READY: {ready_condition.get('message', 'Unknown reason')}")
            else:
                print(f"⏳ Service status: {status}")
        
        # Check latest revision
        latest_revision = service_info['status']['latestReadyRevisionName']
        print(f"📦 Latest revision: {latest_revision}")
        
        # Get traffic allocation
        traffic = service_info['status'].get('traffic', [])
        for t in traffic:
            percent = t.get('percent', 0)
            revision = t.get('revisionName', 'unknown')
            print(f"🚦 Traffic: {percent}% → {revision}")
        
        return service_url, ready_condition['status'] == 'True' if ready_condition else False
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error checking deployment: {e}")
        return None, False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None, False

def main():
    print("🚀 Rice Disease API - Deployment Status Checker")
    print("=" * 50)
    
    service_url, is_ready = check_deployment_status()
    
    if is_ready and service_url:
        print(f"\n🎉 Deployment is successful!")
        print(f"🧪 Test with: python verify_deployment.py {service_url}")
        print(f"📱 Flutter URL: static const String _deployedUrl = '{service_url}';")
    else:
        print(f"\n⏳ Deployment may still be in progress...")
        print(f"💡 Check Cloud Console: https://console.cloud.google.com/run")

if __name__ == "__main__":
    main()