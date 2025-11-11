# Azure Motion File Transfer - Setup Complete

## What We've Accomplished

### 1. Created Comprehensive Test Suite (8/8 Tests Passing)
- **File**: [backend/tests/test_motion_file_transfer.py](backend/tests/test_motion_file_transfer.py)
- **Tests**: 8 unit/integration tests covering the complete transfer pipeline
  - ✅ File upload and conversion
  - ✅ Motion data parsing and storage
  - ✅ Azure blob operations
  - ✅ Error handling (converter failure, missing device)
  - ✅ SAS token generation and authentication
  - ✅ WebSocket broadcast to physicians
  - ✅ Azure credential verification

### 2. Azure Infrastructure Ready
- **Containers Created**:
  - `motion-files` - Stores converted .gltf motion animation files
  - `patient-records` - Stores patient documents

- **Test File Uploaded**:
  - Filename: `test_motion_2025-11-04T05:20:26.697858+00:00.sto`
  - Size: 4,606 bytes
  - Location: `https://strokerehab.blob.core.windows.net/motion-files/test_motion_2025-11-04T05:20:26.697858+00:00.sto`

### 3. Azure Credentials Verified
```
Storage Account: strokerehab
Access Key: [Configured in backend/.env]
```

## Complete Transfer Pipeline

### Step 1: Upload .sto File
```python
# Handled by: setup_azure_containers.py and upload_test_file.py
# Creates motion-files container if not exists
# Uploads raw .sto motion file to Azure blob
```

### Step 2: Call /file_upload Endpoint
```json
POST /file_upload
{
  "filename": "test_motion_2025-11-04T05:20:26.697858+00:00.sto",
  "device_id": 1
}
```

**What happens:**
1. Backend downloads .sto file from Azure blob
2. Sends to converter server: `http://{CONVERTER_IP}:5050/convert`
3. Receives converted .gltf file
4. Uploads .gltf to `motion-files` container
5. Parses motion data and stores readings in database
6. Broadcasts new file to physician via WebSocket

### Step 3: Get SAS Token (For Frontend Access)
```json
GET /sas_token/motion-files
Authorization: Bearer {valid_auth_token}

Response:
{
  "token": "sv=2022-11-02&ss=bfqt&srt=sco&sp=rwdlacupitfx&se=..."
}
```

## Files Created

1. **Test Files**:
   - `backend/test_sto_file.sto` - Mock motion capture file
   - `backend/tests/test_motion_file_transfer.py` - 8 comprehensive tests

2. **Setup Scripts**:
   - `backend/setup_azure_containers.py` - Creates Azure containers
   - `backend/upload_test_file.py` - Uploads test .sto file to Azure
   - `backend/test_file_upload_endpoint.py` - Tests /file_upload endpoint

3. **Code Changes**:
   - `backend/app_setup.py` - Added /file_upload and /sas_token endpoints

## Configuration Required

Add these to your `backend/.env` file:

```env
# Azure Storage (Already configured)
AZURE_STORAGE_ACCOUNT_NAME=strokerehab
AZURE_ACCESS_KEY=SbqgPW/6k/f2BLrJzb9JlFpw0f2VurMhakwT7ant1umNIXcOyRjnxpzPN8ZgmDfTrTG7IwSVTcji+ASthRSd/Q==

# Motion File Converter Server (REQUIRED for actual conversion)
CONVERTER_IP_ADDRESS=192.168.1.100  # Replace with your converter IP

# Backend URL (For testing)
BACKEND_URL=http://localhost:8000
```

## Next Steps to Complete End-to-End Test

### 1. Set CONVERTER_IP_ADDRESS
```bash
# In backend/.env, add:
CONVERTER_IP_ADDRESS=<your_converter_server_ip>
```

The converter server should:
- Be running and listening on port 5050
- Accept POST requests to `/convert`
- Take .sto file and return .gltf file
- Example: `http://{CONVERTER_IP}:5050/convert`

### 2. Start Backend
```bash
cd backend
python app.py
```

### 3. Call /file_upload Endpoint
```bash
curl -X POST http://localhost:8000/file_upload \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "test_motion_2025-11-04T05:20:26.697858+00:00.sto",
    "device_id": 1
  }'
```

Or use the test script:
```bash
python backend/test_file_upload_endpoint.py
```

### 4. Verify in Azure Portal
1. Go to [Azure Portal](https://portal.azure.com)
2. Find storage account `strokerehab`
3. Click Containers → `motion-files`
4. Look for converted file like: `3_2025-11-04T05:20:26...gltf`

## Test Results Summary

```
tests/test_motion_file_transfer.py::test_file_upload_success PASSED           [12%]
tests/test_motion_file_transfer.py::test_file_upload_with_motion_readings PASSED [25%]
tests/test_motion_file_transfer.py::test_file_upload_converter_failure PASSED [37%]
tests/test_motion_file_transfer.py::test_file_upload_missing_device PASSED    [50%]
tests/test_motion_file_transfer.py::test_sas_token_endpoint_exists PASSED     [62%]
tests/test_motion_file_transfer.py::test_sas_token_requires_auth PASSED       [75%]
tests/test_motion_file_transfer.py::test_file_upload_broadcasts_to_physician PASSED [87%]
tests/test_motion_file_transfer.py::test_file_upload_verifies_azure_credentials PASSED [100%]

====== 8 passed in 1.33s ======
```

## Data Flow Diagram

```
┌─────────────────┐
│  IMU Device     │
│  (.sto file)    │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Azure Blob Storage             │
│  Container: motion-files        │
│  ├─ test_motion_...sto (INPUT)  │
│  └─ patient_3_...gltf (OUTPUT)  │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Backend /file_upload Endpoint  │
│  1. Download .sto from Azure    │
│  2. Send to converter           │
│  3. Receive converted .gltf     │
│  4. Upload .gltf to Azure       │
│  5. Parse motion data           │
│  6. Store in database           │
│  7. Broadcast to physician      │
└────────┬────────────────────────┘
         │
         ├─────────────────────┐
         ▼                     ▼
┌──────────────────┐  ┌─────────────────┐
│ Database         │  │ Physician       │
│ motion_files     │  │ (WebSocket)     │
│ motion_readings  │  │ Gets notified   │
└──────────────────┘  └─────────────────┘
```

## Troubleshooting

### Container Not Found
- Run: `python backend/setup_azure_containers.py`

### Cannot upload file
- Check Azure credentials in `.env`
- Run: `python backend/upload_test_file.py`

### Converter connection fails
- Set `CONVERTER_IP_ADDRESS` in `.env`
- Verify converter is running on port 5050
- Test connectivity: `curl http://{CONVERTER_IP}:5050/health`

### Backend returns 500 error
- Check Flask logs for detailed error
- Verify device_id exists in database
- Verify converter is reachable

## Summary

✅ Azure containers created and ready
✅ Test file uploaded to Azure
✅ All unit tests passing (8/8)
✅ Transfer pipeline code implemented
✅ Error handling in place
✅ Authentication/authorization configured

**Status: Ready for end-to-end testing once CONVERTER_IP_ADDRESS is configured**
