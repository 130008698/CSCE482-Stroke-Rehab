# Motion Data Pipeline

This document explains how motion capture data flows through the system, from IMU device recording to 3D visualization.

## End-to-End Flow

```
IMU Device (records movement)
     |
     v
Generates .sto file (OpenSim format, joint angles in radians)
     |
     v
Patient uploads .sto to Azure Blob Storage (motion-files container)
     |    (frontend uses SAS token for direct upload)
     v
Frontend calls POST /file_upload { filename, device_id }
     |
     v
Backend downloads .sto from Azure Blob
     |
     +---> Sends to Converter Service (POST http://<IP>:5050/convert)
     |          |
     |          v
     |     Returns .gltf (3D animated skeletal model)
     |          |
     |          v
     |     Backend uploads .gltf to Azure Blob
     |
     +---> Parses .sto file to extract joint angle statistics
     |          |
     |          v
     |     Creates MotionReading records (min/max per joint)
     |
     v
Creates Motion_File record in database
     |
     v
Emits WebSocket 'new_file' event to physician
     |
     v
Physician views 3D animation (Three.js) + joint readings in dashboard
```

## .sto File Format

The `.sto` format is from OpenSim (biomechanics simulation software). The files contain joint angle time series data.

### Structure

```
nRows=100                              <- number of data rows
nColumns=5                             <- number of columns (including time)
endheader                              <- marks end of header
time  r_shoulder_flexion  l_shoulder_flexion  r_elbow_flexion  l_elbow_flexion
0.000000  0.000000  0.000000  0.000000  0.000000
0.010000  0.017453  0.017453  0.017453  0.017453
0.020000  0.034907  0.034907  0.034907  0.034907
...
```

### Column Naming Convention

Pattern: `{side}_{joint}_{movement_type}`

| Side Prefix | Meaning |
|-------------|---------|
| `r_` | Right side |
| `l_` | Left side |
| (none) | Midline (e.g., pelvis, lumbar) |

| Joint | Possible Movements |
|-------|-------------------|
| `pelvis` | tilt, list, rotation |
| `lumbar` | extension, bending, rotation |
| `shoulder` | flexion, adduction, rotation |
| `elbow` | flexion |
| `wrist` | flexion, deviation |
| `hip` | flexion, adduction, rotation |
| `knee` | flexion |
| `ankle` | flexion |

### Data Values

- **Units**: Radians
- **Time column**: Seconds (first column, always named `time`)
- **Tab-separated** values

## Backend Processing Logic

Location: `backend/app.py`, lines 99-169 (`/file_upload` endpoint)

### Step 1: Download .sto from Azure

```python
blob = BlobClient(
    account_url=f'https://{account_name}.blob.core.windows.net',
    container_name='motion-files',
    blob_name=filename,
    credential=account_key
)
file_data = blob.download_blob(max_concurrency=1, encoding='UTF-8').readall()
```

### Step 2: Convert to .gltf

```python
files = {'file': (filename, file_data)}
converter_ip = os.environ.get('CONVERTER_IP_ADDRESS')
response = requests.post(f'http://{converter_ip}:5050/convert', files=files)
converted_file = response.content
```

### Step 3: Upload .gltf to Azure

```python
new_filename = f'{device.patient.id}_{datetime.now(timezone.utc)}.gltf'
container.upload_blob(name=new_filename, data=converted_file, ...)
```

### Step 4: Parse Joint Angles

```python
farr = file_data.split('\n')
labelarr = farr[4].split()        # Line 5 = column headers (0-indexed line 4)
min_max_dict = {}

for line in farr[5:]:              # Data starts at line 6 (0-indexed line 5)
    readings = line.split()
    for i in range(len(readings)):
        double_reading = float(readings[i]) * 180 / math.pi    # Radians -> Degrees
        if double_reading != 0:                                  # Skip zeros
            if labelarr[i] in min_max_dict:
                min_max_dict[labelarr[i]][0] = min(...)          # Track min
                min_max_dict[labelarr[i]][1] = max(...)          # Track max
            else:
                min_max_dict[labelarr[i]] = [double_reading, double_reading]
```

### Step 5: Store Results

For each joint (excluding `time`), creates a `MotionReading` record:
- `name`: Joint name (e.g., `r_shoulder_flexion`)
- `min`: Minimum angle in degrees
- `max`: Maximum angle in degrees
- `motion_file_id`: Reference to the Motion_File record

### Step 6: Notify Physician

```python
chat_id = Chat.query.filter_by(patient_id=device.patient.id).first().id
socket.emit('new_file', data={
    'motion_file': motion_file.dict(),
    'motion_readings': [mr.dict() for mr in motion_readings]
}, to=chat_id)
```

## Converter Service

- **Docker image**: `enigmap2/strokerehab`
- **Port**: 5050
- **Endpoint**: `POST /convert`
- **Input**: `.sto` file (multipart form upload)
- **Output**: `.gltf` file (3D animated skeletal model)
- **Start command**: `/bin/bash -c "cd /root/flashApp; ./start.sh"`

The converter transforms OpenSim motion data into a 3D skeletal animation format compatible with Three.js.

## Database Models

### Motion_File (`backend/models/motion_file.py`)

| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Auto-increment |
| name | String | Filename (e.g., `3_2025-01-01.gltf`) |
| url | String | Azure Blob URL |
| type | String | File type (`gltf`, `sto`) |
| createdAt | DateTime | Upload timestamp |
| patient_id | Integer (FK) | References `users.id` |

### MotionReading (`backend/models/motion_reading.py`)

| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Auto-increment |
| name | String | Joint name (e.g., `r_shoulder_flexion`) |
| min | Float | Minimum angle in degrees |
| max | Float | Maximum angle in degrees |
| motion_file_id | Integer (FK) | References `motion_files.id` |

## 3D Visualization

Location: `frontend/src/graphics/render.jsx`

### How it works

1. Frontend fetches SAS token: `GET /sas_token/motion-files`
2. Loads .gltf file from Azure using URL + SAS token
3. Three.js scene setup:
   - **Camera**: PerspectiveCamera at position (10, 5, 5)
   - **Lighting**: SpotLight with shadows
   - **Ground plane**: Gray mesh for reference
4. Model adjustments:
   - Rotation matrix: `-PI/2` on X axis (OpenSim swaps Y and Z axes)
   - Scale: 3x for visibility
5. Animation: `AnimationMixer` plays all clips, updates at 0.01s per frame
6. Controls: `OrbitControls` for interactive rotation/zoom

### Frontend Display

**MotionFilesTab** (`frontend/src/components/MotionFilesTab.jsx`)
- Lists all motion files for a patient
- Click to select a file for 3D viewing

**MotionReadingsTab** (`frontend/src/components/MotionReadingsTab.jsx`)
- Groups readings by joint name (first part before `_`)
  - e.g., `r_shoulder_flexion` -> grouped under "r"
- Shows expandable sections per joint
- Displays min/max values in degrees
