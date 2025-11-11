"""
Script to test the /file_upload endpoint
Note: This requires the converter to be running at CONVERTER_IP_ADDRESS:5050
"""
import os
import sys
import requests
import json
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding='utf-8')
load_dotenv()

# Get the filename from the previous upload
filename = "test_motion_2025-11-04T05:20:26.697858+00:00.sto"
device_id = 1
converter_ip = os.environ.get('CONVERTER_IP_ADDRESS')

print("[INFO] File Upload Test")
print(f"   Filename: {filename}")
print(f"   Device ID: {device_id}")
print(f"   Converter IP: {converter_ip}")

if not converter_ip:
    print("\n[ERROR] CONVERTER_IP_ADDRESS not set in .env")
    print("   Set it to your converter server IP (e.g., 192.168.1.100)")
    exit(1)

# Check if converter is reachable
print(f"\n[INFO] Checking converter at {converter_ip}:5050...")
try:
    response = requests.get(f'http://{converter_ip}:5050/health', timeout=5)
    print(f"   [OK] Converter is reachable")
except requests.exceptions.ConnectionError:
    print(f"   [ERROR] Cannot reach converter at {converter_ip}:5050")
    print(f"\n   Make sure:")
    print(f"   1. Converter server is running")
    print(f"   2. CONVERTER_IP_ADDRESS={converter_ip} is correct")
    print(f"   3. Converter is listening on port 5050")
    exit(1)
except Exception as e:
    print(f"   [WARNING] {type(e).__name__}: {str(e)}")

# Call the /file_upload endpoint
backend_url = os.environ.get('BACKEND_URL', 'http://localhost:8000')
print(f"\n[INFO] Calling /file_upload endpoint...")
print(f"   Backend URL: {backend_url}")

data = {
    'filename': filename,
    'device_id': device_id
}

try:
    response = requests.post(
        f'{backend_url}/file_upload',
        json=data,
        timeout=30
    )

    print(f"\n[INFO] Response Status: {response.status_code}")
    print(f"\n[INFO] Response Body:")
    try:
        response_json = response.json()
        print(f"   {json.dumps(response_json, indent=2)}")
    except:
        print(f"   {response.text}")

    if response.status_code == 200:
        print(f"\n[SUCCESS] File upload processed successfully!")
        print(f"\n[INFO] Next steps:")
        print(f"   1. Check Azure portal for converted .gltf file")
        print(f"   2. Go to: motion-files container")
        print(f"   3. Look for file like: 3_2025-11-04T05:20:26...gltf")
    else:
        print(f"\n[ERROR] Upload failed with status {response.status_code}")

except requests.exceptions.ConnectionError:
    print(f"\n[ERROR] Cannot reach backend at {backend_url}")
    print(f"   Make sure backend is running:")
    print(f"   cd backend && python app.py")
except Exception as e:
    print(f"\n[ERROR] Request failed:")
    print(f"   {type(e).__name__}: {str(e)}")
    exit(1)
