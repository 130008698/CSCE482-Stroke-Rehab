# User Guide (for Researchers)

This guide explains how to use the Stroke Rehabilitation Web App from a researcher's perspective.

## Getting Started

1. Navigate to the app URL (local: http://localhost:5173)
2. Click **Log In** - you'll be redirected to the Auth0 login page
3. Sign in with your credentials
4. You'll be redirected to your role-specific dashboard

> **First-time users:** If you see a "waiting" message, an admin needs to add you to the system first. Contact your admin to create your account with the correct role.

---

## Patient Dashboard

After logging in as a **Patient**, you have access to:

### Messaging

- Chat with your assigned physician in real-time
- Messages are delivered instantly via WebSocket
- Chat history is preserved and can be scrolled through

### Motion Files

- View your uploaded motion capture recordings
- Click on a file to see the **3D animated visualization**
  - The animation shows your skeletal movement during the recording
  - Use mouse to rotate, scroll to zoom
- View **motion readings** for each file:
  - Readings are grouped by joint (shoulder, elbow, wrist, etc.)
  - Each joint shows minimum and maximum angles reached (in degrees)

### VR Sessions (if enabled)

- View VR therapy session recordings
- Each session shows controller movement data

### Medical Records

- View documents uploaded by your physician:
  - Medical History
  - Exercise Records
  - Lab Results

### Medications

- View your prescribed medications
- See dosage and instructions
- Log when you take medication

---

## Physician Dashboard

After logging in as a **Physician**, you have access to:

### Patient List

- View all your assigned patients
- Select a patient to see their full profile

### For Each Patient:

#### Messaging

- Chat with the patient in real-time
- Receive notifications when new motion files are uploaded

#### Motion Files

- View patient's uploaded motion recordings
- Click a file to see the **3D animated visualization**
  - The skeleton model shows the patient's recorded movement
  - Rotate and zoom to examine the motion from different angles
- View **motion readings** (joint angle statistics):
  - See min/max range of motion for each joint
  - Compare readings across sessions to track progress

#### VR Sessions

- View VR therapy session recordings uploaded by the patient

#### Medical Records

- Upload medical documents for the patient:
  - **Medical History**: Past medical records
  - **Exercise Records**: Therapy exercise documentation
  - **Lab Results**: Test results and reports
- Documents are stored in Azure Blob Storage

#### Medications

- Prescribe new medications (name, dosage, instructions)
- Update existing prescriptions
- View medication intake logs

### Creating New Patients

1. Click the add patient button
2. Enter patient's first name, last name, and email address
3. Your physician ID is automatically associated
4. If the patient already has an Auth0 account, they can log in immediately
5. If not, they'll be added as "pending" until they create an Auth0 account

---

## Admin Dashboard

After logging in as an **Admin**, you can:

### User Management

- View all users (admins, physicians, patients)
- Create new physicians and admins
- Delete users (removes from both database and Auth0)

### Device Management

- View all IMU devices
- Create new devices
- Assign devices to patients (one device per patient)
- View unassigned devices

---

## Key Workflows for Research

### Recording Motion Data

1. **Capture**: Use the IMU device to record patient movement
   - Device generates a `.sto` file (OpenSim format)
2. **Upload**: Upload the `.sto` file to the system
   - File is stored in Azure Blob Storage
3. **Processing**: System automatically:
   - Converts `.sto` to `.gltf` (3D animation)
   - Extracts joint angle statistics (min/max per joint)
   - Notifies the physician
4. **Review**: Physician views:
   - 3D animation of the movement
   - Joint range-of-motion data

### Tracking Patient Progress

1. View motion files chronologically
2. Compare joint readings across sessions
3. Look for improvements in range of motion (min/max angles)
4. Use the date filter to view files from specific periods

### VR Therapy Sessions

1. Patient performs VR therapy exercises
2. Controller position data is recorded (CSV/XLSX or via Unreal Engine)
3. Data is uploaded to the system
4. Physician reviews controller movement data

---

## Tips

- **3D Viewer**: Use mouse drag to rotate, scroll wheel to zoom, the model auto-plays the recorded animation
- **Motion Readings**: Click on a joint group to expand and see individual measurements
- **Chat**: Messages are delivered in real-time - no need to refresh the page
- **File Upload**: Make sure the file format is correct (`.sto` for motion data, `.csv`/`.xlsx` for VR sessions)
