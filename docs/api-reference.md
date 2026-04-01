# API Reference

All endpoints require a valid Auth0 JWT token in the `Authorization: Bearer <token>` header unless noted otherwise.

## Patients (`/patients`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/patients/` | Physician, Admin | List all patients |
| GET | `/patients/<id>` | Patient, Physician | Get patient by ID |
| POST | `/patients/` | Physician | Create new patient |
| PUT | `/patients/<id>` | Physician | Update patient |
| DELETE | `/patients/<id>` | Physician | Delete patient (also removes from Auth0) |

**POST /patients/** - Create Patient
```json
// Request
{
  "first_name": "John",
  "last_name": "Doe",
  "email_address": "john@example.com",
  "physician_id": 1
}

// Response
{
  "id": 5,
  "first_name": "John",
  "last_name": "Doe",
  "email_address": "john@example.com",
  "is_patient": true,
  "is_physician": false,
  "is_admin": false,
  "pending": true
}
```

> **Note:** Creating a patient also creates a `PatientPhysician` mapping and a `Chat` record for messaging. If the patient's email already exists in Auth0, their role is assigned automatically and `pending` will be `false`.

---

## Physicians (`/physicians`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/physicians/` | Admin | List all physicians |
| GET | `/physicians/<id>` | Physician, Admin | Get physician by ID |
| POST | `/physicians/` | Admin | Create new physician |
| PUT | `/physicians/<id>` | Admin | Update physician |
| DELETE | `/physicians/<id>` | Admin | Delete physician |

**POST /physicians/** - Create Physician
```json
// Request
{
  "first_name": "Dr. Jane",
  "last_name": "Smith",
  "email_address": "jane@example.com"
}
```

---

## Admins (`/admins`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/admins/` | Admin | List all admins |
| GET | `/admins/<id>` | Admin | Get admin by ID |
| POST | `/admins/` | Admin | Create new admin |
| PUT | `/admins/<id>` | Admin | Update admin |
| DELETE | `/admins/<id>` | Admin | Delete admin |

---

## Devices (`/devices`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/devices/` | Admin | List all devices |
| GET | `/devices/<id>` | Admin | Get device by ID |
| POST | `/devices/` | Admin | Create unassigned device |
| PUT | `/devices/<id>/assign` | Admin | Assign device to patient |
| DELETE | `/devices/<id>` | Admin | Delete device |
| GET | `/devices/patient/<patient_id>` | Admin | Get device for a patient |
| GET | `/devices/unassigned` | Admin | List unassigned devices |

**PUT /devices/1/assign** - Assign to Patient
```json
// Request
{ "patient_id": 3 }

// To unassign:
{ "patient_id": null }
```

> **Constraint:** Each patient can have only one device assigned.

---

## Motion Files (`/motion_files`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/motion_files/` | Patient, Physician | List all motion files |
| GET | `/motion_files/<id>` | Patient, Physician | Get motion file by ID |
| POST | `/motion_files/create` | Patient, Physician | Create motion file record |
| PUT | `/motion_files/<id>/assign` | Patient, Physician | Assign to patient |
| DELETE | `/motion_files/delete/<id>` | Patient, Physician | Delete (DB + Azure blob) |
| GET | `/motion_files/patient/<patient_id>` | Patient, Physician | Get files for patient |
| GET | `/motion_files/patient/<patient_id>/after/<YYYY-MM-DD>` | Patient, Physician | Get files after date |

**POST /motion_files/create**
```json
// Request
{
  "name": "session_2025.gltf",
  "url": "https://strokerehab.blob.core.windows.net/motion-files/session_2025.gltf",
  "type": "gltf",
  "email": "patient@example.com"
}
```

---

## Motion Readings (`/motion_readings`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/motion_readings/<motion_file_id>` | Patient, Physician | Get all readings for a motion file |

**Response:**
```json
[
  { "id": 1, "name": "r_shoulder_flexion", "min": 5.2, "max": 85.7, "motion_file_id": 1 },
  { "id": 2, "name": "l_elbow_flexion", "min": 2.1, "max": 120.3, "motion_file_id": 1 }
]
```

---

## VR Sessions (`/vr_sessions`) - IN DEVELOPMENT

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| POST | `/vr_sessions/upload` | Patient, Physician | Upload CSV/XLSX session file |
| POST | `/vr_sessions/api_sync` | (API Key) | Sync from Unreal Engine |
| GET | `/vr_sessions/patient/<patient_id>` | Patient, Physician | List sessions for patient |
| GET | `/vr_sessions/<id>` | Patient, Physician | Get session details |
| GET | `/vr_sessions/<id>/frames` | Patient, Physician | Get frame data |
| DELETE | `/vr_sessions/<id>` | Patient, Physician | Delete session |

**POST /vr_sessions/upload** (multipart form)
```
file: <CSV or XLSX file>
patient_id: 3
```

**POST /vr_sessions/api_sync** (from Unreal Engine)
```
Header: X-API-Key: <VR_API_KEY value>

// Request body
{
  "patient_id": 3,
  "name": "VR Session 2025-01-01",
  "frames": [
    {
      "timestamp": 0.0,
      "right_x": 1.0, "right_y": 2.0, "right_z": 3.0,
      "right_roll": 0.1, "right_pitch": 0.2, "right_yaw": 0.3,
      "left_x": -1.0, "left_y": 2.0, "left_z": 3.0,
      "left_roll": 0.1, "left_pitch": 0.2, "left_yaw": 0.3
    }
  ]
}
```

**GET /vr_sessions/1/frames?downsample=5** - Get frames (every 5th frame)
```json
[
  {
    "id": 1, "vr_session_id": 1, "timestamp": 0.0,
    "right_x": 1.0, "right_y": 2.0, "right_z": 3.0,
    "right_roll": 0.1, "right_pitch": 0.2, "right_yaw": 0.3,
    "left_x": -1.0, "left_y": 2.0, "left_z": 3.0,
    "left_roll": 0.1, "left_pitch": 0.2, "left_yaw": 0.3
  }
]
```

---

## Chat Messages (`/chat_messages`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/chat_messages/<patient_id>/<physician_id>` | Patient, Physician | Get chat history |

> **Note:** Real-time messaging uses WebSocket (see below). This endpoint retrieves chat history.

---

## Patient Documents (`/patient_documents`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/patient_documents/` | Patient, Physician | List all documents |
| GET | `/patient_documents/<id>` | Patient, Physician | Get document by ID |
| POST | `/patient_documents/create` | Patient, Physician | Create document record |
| PUT | `/patient_documents/<id>` | Patient, Physician | Update document |
| DELETE | `/patient_documents/<id>` | Patient, Physician | Delete (DB + Azure blob) |
| GET | `/patient_documents/patient/<patient_id>` | Patient, Physician | Get docs for patient |
| GET | `/patient_documents/patient/<patient_id>/type/<type>` | Patient, Physician | Filter by type |
| GET | `/patient_documents/patient/<patient_id>/after/<YYYY-MM-DD>` | Patient, Physician | Filter by date |

**Document types:** `medical_history`, `exercise_record`, `lab_result`

**POST /patient_documents/create**
```json
{
  "name": "lab_report.pdf",
  "url": "https://strokerehab.blob.core.windows.net/patient-records/lab_report.pdf",
  "type": "lab_result",
  "patient_id": 3
}
```

---

## Medications (`/medications`)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/medications/patient/<patient_id>` | Patient, Physician | Get medications for patient |
| GET | `/medications/<id>` | Patient, Physician | Get medication by ID |
| POST | `/medications/` | Patient, Physician | Create medication |
| PUT | `/medications/<id>` | Patient, Physician | Update medication |
| POST | `/medications/<id>/log` | Patient, Physician | Log medication intake |
| DELETE | `/medications/<id>` | Patient, Physician | Delete medication |

**POST /medications/**
```json
{
  "patient_id": 3,
  "name": "Aspirin",
  "dosage": "100mg",
  "instructions": "Once daily with food"
}
```

---

## Azure Integration

### SAS Token

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| GET | `/sas_token/<container_name>` | Patient, Physician | Get temporary Azure access token |

Containers: `motion-files`, `patient-records`

Token is valid for **1 hour** with read, write, and delete permissions.

### File Upload (Motion Pipeline)

| Method | URL | Roles | Description |
|--------|-----|-------|-------------|
| POST | `/file_upload` | (none - no auth) | Trigger motion file conversion pipeline |

```json
// Request
{
  "filename": "test_motion_2025-11-04.sto",
  "device_id": 1
}
```

> **Warning:** This endpoint currently has no authentication. See [Motion Data Pipeline](motion-data-pipeline.md) for the full flow.

---

## WebSocket Events (Socket.IO)

### Client -> Server

| Event | Payload | Description |
|-------|---------|-------------|
| `connect` | (JWT in headers) | Authenticate user, sync roles |
| `join` | `{ patient_id, physician_id }` | Join a chat room |
| `leave` | `{ patient_id, physician_id }` | Leave a chat room |
| `message` | `{ patient_id, physician_id, content, sender }` | Send a chat message |

### Server -> Client

| Event | Payload | When |
|-------|---------|------|
| `user_info` | User object | Successful authentication |
| `wait` | `{ message }` | New user without roles (needs admin approval) |
| `relogin` | `{ message }` | Roles updated, user should refresh |
| `message` | ChatMessage object | New chat message received |
| `new_file` | `{ motion_file, motion_readings }` | New motion file uploaded |
| `new_vr_session` | `{ vr_session }` | New VR session uploaded |
