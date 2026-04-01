# System Architecture

## High-Level Overview

```
+-------------------+     +------------------+     +-------------------+
|                   |     |                  |     |                   |
|   React Frontend  |<--->|  Flask Backend   |<--->|   PostgreSQL DB   |
|   (Vite + Auth0)  |     |  (SocketIO)      |     |                   |
|                   |     |                  |     +-------------------+
+-------------------+     +--------+---------+
        |                          |
        |                          |
+-------v----------+     +--------v---------+
|                  |     |                  |
|  Azure Blob      |     |  Converter       |
|  Storage         |     |  Service (Docker) |
|                  |     |  Port 5050       |
+------------------+     +------------------+
```

### Communication

- **Frontend <-> Backend**: REST API (HTTP) + WebSocket (Socket.IO)
- **Frontend <-> Azure Blob**: Direct file read via SAS token
- **Backend <-> Azure Blob**: File upload/download via Azure SDK
- **Backend <-> Converter**: HTTP POST to convert `.sto` -> `.gltf`
- **Backend <-> Auth0**: JWT validation + Management API for role sync

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 19, Vite | UI framework and build tool |
| **Styling** | Tailwind CSS | Utility-first CSS |
| **3D Visualization** | Three.js, GLTFLoader | Render motion animations |
| **Authentication** | Auth0 (`@auth0/auth0-react`) | Login, JWT tokens |
| **Real-time** | Socket.IO (`socket.io-client`) | Chat messaging, notifications |
| **Backend** | Flask 3.1.0 | REST API server |
| **ORM** | SQLAlchemy 2.0 + Flask-Migrate | Database operations and migrations |
| **WebSocket** | Flask-SocketIO + Eventlet | Real-time server events |
| **Database** | PostgreSQL | Data storage |
| **File Storage** | Azure Blob Storage | Motion files, patient documents |
| **Auth** | Auth0 + python-jose | JWT validation, role management |
| **Security** | Talisman, Flask-CORS | HTTPS enforcement, CORS |
| **Deployment** | Azure Web App + Static Web App | Cloud hosting |
| **CI/CD** | GitHub Actions | Automated testing and deployment |

## Directory Structure

### Backend (`backend/`)

```
backend/
├── app.py                    # Main Flask entry point (production)
├── app_setup.py              # App factory for testing
├── extensions.py             # Shared instances: db (SQLAlchemy), socket (SocketIO)
├── auth.py                   # Auth0 JWT validation, @requires_auth decorator
├── auth0.py                  # Auth0 Management API helpers
├── conftest.py               # Pytest fixtures and test database setup
├── seed.py                   # Database seeding script (test data)
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (DO NOT COMMIT)
├── test_sto_file.sto         # Sample motion capture file for testing
│
├── models/                   # SQLAlchemy models
│   ├── base.py               # Declarative base class
│   ├── user.py               # User model (admin/physician/patient)
│   ├── patient_physician.py  # Patient-physician assignment (1:1)
│   ├── chat.py               # Chat room (1 per patient-physician pair)
│   ├── chat_message.py       # Individual messages
│   ├── device.py             # IMU device
│   ├── motion_file.py        # Uploaded motion file metadata
│   ├── motion_reading.py     # Joint angle min/max stats
│   ├── vr_session.py         # VR therapy session (IN DEVELOPMENT)
│   ├── vr_frame.py           # Per-frame VR controller data (IN DEVELOPMENT)
│   ├── patient_document.py   # Medical documents
│   └── medication.py         # Prescriptions
│
├── controllers/              # Route blueprints
│   ├── patient.py            # /patients
│   ├── physician.py          # /physicians
│   ├── admin.py              # /admins
│   ├── device.py             # /devices
│   ├── motion_file.py        # /motion_files
│   ├── motion_readings.py    # /motion_readings
│   ├── vr_session.py         # /vr_sessions (IN DEVELOPMENT)
│   ├── chat_message.py       # /chat_messages
│   ├── patient_document.py   # /patient_documents
│   ├── medication.py         # /medications
│   ├── connection.py         # WebSocket connect/disconnect + user sync
│   └── messaging.py          # WebSocket chat events (join, leave, message)
│
├── migrations/               # Alembic database migrations
│   └── versions/             # Migration scripts (run with flask db upgrade)
│
├── tests/                    # Test files
│   ├── test_*_unit.py        # Unit tests
│   └── test_*_integration.py # Integration tests
│
└── utility scripts
    ├── create_tables.py          # Initialize DB schema (legacy)
    ├── delete.py                 # Delete test data
    ├── setup_azure_containers.py # Create Azure blob containers
    └── upload_test_file.py       # Upload test .sto file to Azure
```

### Frontend (`frontend/`)

```
frontend/
├── package.json              # Dependencies and scripts
├── vite.config.js            # Build configuration
├── tailwind.config.js        # Tailwind CSS config
├── vitest.config.js          # Test configuration
├── staticwebapp.config.json  # Azure Static Web Apps routing
│
├── src/
│   ├── main.jsx              # App entry point
│   ├── App.jsx               # Root component, routing (react-router-dom)
│   ├── constants.js          # BACKEND_URL constant
│   │
│   ├── pages/                # Top-level page components
│   │   ├── Home.jsx          # Login/welcome page
│   │   ├── PatientView.jsx   # Patient dashboard
│   │   ├── PhysicianView.jsx # Physician dashboard
│   │   ├── AdminView.jsx     # Admin panel
│   │   ├── MedicalHistoryPage.jsx
│   │   ├── ExerciseRecordsPage.jsx
│   │   └── LabResultsPage.jsx
│   │
│   ├── components/           # Reusable UI components
│   │   ├── SocketProvider.jsx     # WebSocket context provider
│   │   ├── ProtectedRoute.jsx     # Role-based route guard
│   │   ├── AccessibilityMenu.jsx  # High contrast, font size
│   │   ├── MotionFilesTab.jsx     # Motion file browser
│   │   ├── MotionReadingsTab.jsx  # Joint readings display
│   │   ├── MedicalRecords.jsx     # Document upload/view
│   │   ├── Medications.jsx        # Medication list
│   │   ├── DeviceManagement.jsx   # Device assignment UI
│   │   ├── AddPatient.jsx         # Patient creation form
│   │   └── ...
│   │
│   ├── apis/                 # Backend API service functions
│   │   ├── patientService.jsx
│   │   ├── physicianService.jsx
│   │   ├── adminService.jsx
│   │   ├── deviceService.jsx
│   │   ├── motionFileService.jsx
│   │   ├── medicationService.jsx
│   │   ├── messagesService.jsx
│   │   ├── patientDocumentService.jsx
│   │   ├── sasTokenService.jsx
│   │   └── getUserRole.jsx
│   │
│   ├── graphics/
│   │   └── render.jsx        # Three.js 3D motion visualization
│   │
│   ├── utils/
│   │   ├── fetchFromApi.jsx  # HTTP wrapper with auth
│   │   └── roleNavigation.jsx
│   │
│   └── tests/                # Vitest test files
│       ├── setup.js
│       └── *.test.jsx
```

## Database Schema (ER Diagram)

```
+------------------+       +----------------------+       +------------------+
|      users       |       |  patient_physicians  |       |      chats       |
+------------------+       +----------------------+       +------------------+
| id (PK)          |<------| patient_id (FK,UNQ)  |       | id (PK)          |
| first_name       |<------| physician_id (FK)    |       | patient_id (FK)  |-->users
| last_name        |       +----------------------+       | physician_id(FK) |-->users
| email_address(UNQ|                                      +------------------+
| is_admin         |                                              |
| is_physician     |       +------------------+           +-------v----------+
| is_patient       |       |    devices       |           |  chat_messages   |
| pending          |       +------------------+           +------------------+
+------------------+       | id (PK)          |           | id (PK)          |
        |                  | patient_id(FK,UNQ|-->users   | chat_id (FK)     |
        |                  +------------------+           | sender (FK)      |-->users
        |                                                 | content          |
        |                                                 | timestamp        |
        |                                                 +------------------+
        |
        |       +------------------+       +------------------+
        +------>|  motion_files    |       | motion_readings  |
        |       +------------------+       +------------------+
        |       | id (PK)          |<------| id (PK)          |
        |       | name             |       | motion_file_id(FK|
        |       | url              |       | name (joint name)|
        |       | type (sto/gltf)  |       | min (float, deg) |
        |       | createdAt        |       | max (float, deg) |
        |       | patient_id (FK)  |       +------------------+
        |       +------------------+
        |
        |       +------------------+       +------------------+
        +------>|  vr_sessions     |       |   vr_frames      |
        |       | (IN DEVELOPMENT) |       |  (IN DEVELOPMENT)|
        |       +------------------+       +------------------+
        |       | id (PK)          |<------| id (PK)          |
        |       | name             |       | vr_session_id(FK)|
        |       | source           |       | timestamp        |
        |       | duration_seconds |       | right_x/y/z      |
        |       | frame_count      |       | right_roll/pitch |
        |       | createdAt        |       | right_yaw        |
        |       | patient_id (FK)  |       | left_x/y/z       |
        |       +------------------+       | left_roll/pitch  |
        |                                  | left_yaw         |
        |                                  +------------------+
        |
        |       +--------------------+     +------------------+
        +------>| patient_documents  |     |   medications    |
                +--------------------+     +------------------+
                | id (PK)            |     | id (PK)          |
                | patient_id (FK)    |     | patient_id (FK)  |
                | name               |     | name             |
                | url                |     | dosage           |
                | type (enum)        |     | instructions     |
                | createdAt          |     | last_taken       |
                +--------------------+     +------------------+
```

### Key Relationships

- **User** can be admin, physician, and/or patient (boolean flags)
- **Patient:Physician** = 1:1 via `patient_physicians` table
- **Patient:Device** = 1:1 (one IMU device per patient)
- **Patient:Chat** = 1:1 with their assigned physician
- **Motion_File** -> many **MotionReadings** (one per joint)
- **VRSession** -> many **VRFrames** (one per captured frame, cascading delete)
- **PatientDocument.type** is an enum: `MEDICAL_HISTORY`, `EXERCISE_RECORD`, `LAB_RESULT`
