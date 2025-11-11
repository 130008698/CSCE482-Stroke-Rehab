"""
Script to upload a test .sto file to Azure and verify the transfer process
"""
import os
import sys
from dotenv import load_dotenv
from azure.storage.blob import BlobClient, ContainerClient
from datetime import datetime, timezone

# Set UTF-8 encoding for output
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

# Get Azure credentials
account_name = os.environ.get('AZURE_STORAGE_ACCOUNT_NAME')
account_key = os.environ.get('AZURE_ACCESS_KEY')

if not account_name or not account_key:
    print("[ERROR] AZURE_STORAGE_ACCOUNT_NAME or AZURE_ACCESS_KEY not set in .env")
    print("\nPlease add these to your backend/.env file:")
    print("AZURE_STORAGE_ACCOUNT_NAME=strokerehab")
    print("AZURE_ACCESS_KEY=<your-key>")
    exit(1)

print("[INFO] Azure Credentials:")
print(f"   Account Name: {account_name}")
print(f"   Access Key: {account_key[:20]}...")

# Read the test .sto file
test_file_path = os.path.join(os.path.dirname(__file__), 'test_sto_file.sto')

if not os.path.exists(test_file_path):
    print(f"[ERROR] Test file not found at {test_file_path}")
    exit(1)

with open(test_file_path, 'r') as f:
    sto_content = f.read()

print(f"\n[INFO] Test File:")
print(f"   Path: {test_file_path}")
print(f"   Size: {len(sto_content)} bytes")
print(f"   Lines: {len(sto_content.splitlines())}")

# Upload to Azure
filename = f"test_motion_{datetime.now(timezone.utc).isoformat()}.sto"

try:
    print(f"\n[INFO] Uploading to Azure...")
    print(f"   Container: motion-files")
    print(f"   Filename: {filename}")

    container = ContainerClient(
        account_url=f'https://{account_name}.blob.core.windows.net',
        container_name='motion-files',
        credential=account_key
    )

    # Upload the file
    blob_client = container.upload_blob(
        name=filename,
        data=sto_content,
        overwrite=True
    )

    print(f"\n[SUCCESS] Successfully uploaded to Azure!")
    print(f"   Blob URL: {blob_client.url}")
    print(f"\n[INFO] Next steps:")
    print(f"   1. Call the /file_upload endpoint with:")
    print(f"      - filename: {filename}")
    print(f"      - device_id: 1 (or your device ID)")
    print(f"   2. Ensure CONVERTER_IP_ADDRESS is set and converter is running")
    print(f"   3. Check Azure portal for converted .gltf file in motion-files container")

    # List files in container
    print(f"\n[INFO] Current files in motion-files container:")
    blobs = container.list_blobs()
    for blob in blobs:
        print(f"   - {blob.name} ({blob.size} bytes)")

except Exception as e:
    print(f"\n[ERROR] Error uploading to Azure:")
    print(f"   {type(e).__name__}: {str(e)}")
    print(f"\n[INFO] Troubleshooting:")
    print(f"   1. Verify AZURE_STORAGE_ACCOUNT_NAME is correct: {account_name}")
    print(f"   2. Verify AZURE_ACCESS_KEY is valid and not expired")
    print(f"   3. Check that motion-files container exists in your storage account")
    print(f"   4. Go to Azure Portal > Storage Account > Containers > motion-files")
    exit(1)
