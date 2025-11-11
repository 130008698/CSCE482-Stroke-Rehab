"""
Script to set up Azure containers for motion files and patient records
"""
import os
import sys
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient

sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

account_name = os.environ.get('AZURE_STORAGE_ACCOUNT_NAME')
account_key = os.environ.get('AZURE_ACCESS_KEY')

if not account_name or not account_key:
    print("[ERROR] Missing Azure credentials in .env")
    exit(1)

print("[INFO] Setting up Azure containers...")
print(f"   Account: {account_name}")

try:
    # Create BlobServiceClient
    blob_service_client = BlobServiceClient(
        account_url=f'https://{account_name}.blob.core.windows.net',
        credential=account_key
    )

    containers = ['motion-files', 'patient-records']

    for container_name in containers:
        try:
            print(f"\n[INFO] Checking container: {container_name}")
            container_client = blob_service_client.get_container_client(container_name)
            properties = container_client.get_container_properties()
            print(f"   [OK] Container already exists")
        except Exception as e:
            if "ContainerNotFound" in str(e):
                print(f"   [INFO] Creating container: {container_name}")
                blob_service_client.create_container(name=container_name)
                print(f"   [SUCCESS] Container created")
            else:
                raise

    # List all containers
    print(f"\n[INFO] Current containers in {account_name}:")
    containers = blob_service_client.list_containers()
    for container in containers:
        print(f"   - {container.name}")

    print(f"\n[SUCCESS] Setup complete! You can now upload files.")

except Exception as e:
    print(f"\n[ERROR] Setup failed:")
    print(f"   {type(e).__name__}: {str(e)}")
    exit(1)
