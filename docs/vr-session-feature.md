# VR Session Feature (In Development)

> **Status:** This feature is under active development on the `LIVELABTest` branch. It has NOT been merged to `main` yet.

## Overview

The VR Session feature captures VR controller position and rotation data during therapy sessions. Each frame records the 3D position (x, y, z) and orientation (roll, pitch, yaw) of both left and right controllers.

## Data Model

### VRSession (`backend/models/vr_session.py`)

| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Auto-increment |
| name | String | Session name |
| source | String | `'upload'` (CSV/XLSX) or `'api_sync'` (Unreal Engine) |
| duration_seconds | Float | Total session duration |
| frame_count | Integer | Number of captured frames |
| createdAt | DateTime | Session creation timestamp |
| patient_id | Integer (FK) | References `users.id` |

### VRFrame (`backend/models/vr_frame.py`)

Each frame captures 12 floating-point values (6 per controller):

| Column | Type | Description |
|--------|------|-------------|
| id | Integer (PK) | Auto-increment |
| vr_session_id | Integer (FK) | References `vr_sessions.id` |
| timestamp | Float | Time in seconds from session start |
| **Right Controller** | | |
| right_x | Float | X position |
| right_y | Float | Y position |
| right_z | Float | Z position |
| right_roll | Float | Roll rotation |
| right_pitch | Float | Pitch rotation |
| right_yaw | Float | Yaw rotation |
| **Left Controller** | | |
| left_x | Float | X position |
| left_y | Float | Y position |
| left_z | Float | Z position |
| left_roll | Float | Roll rotation |
| left_pitch | Float | Pitch rotation |
| left_yaw | Float | Yaw rotation |

## Data Input Methods

### Method 1: CSV/XLSX File Upload

**Endpoint:** `POST /vr_sessions/upload`

Upload a CSV or XLSX file with controller data. The parser supports flexible column naming:

| Data Field | Accepted Column Names |
|-----------|----------------------|
| Timestamp | `timestamp`, `time`, `game_time` |
| Right X | `right_x`, `right_hand_x`, `rx` |
| Right Y | `right_y`, `right_hand_y`, `ry` |
| Right Z | `right_z`, `right_hand_z`, `rz` |
| Right Roll | `right_roll`, `right_hand_roll`, `r_roll` |
| Right Pitch | `right_pitch`, `right_hand_pitch`, `r_pitch` |
| Right Yaw | `right_yaw`, `right_hand_yaw`, `r_yaw` |
| Left X | `left_x`, `left_hand_x`, `lx` |
| Left Y | `left_y`, `left_hand_y`, `ly` |
| Left Z | `left_z`, `left_hand_z`, `lz` |
| Left Roll | `left_roll`, `left_hand_roll`, `l_roll` |
| Left Pitch | `left_pitch`, `left_hand_pitch`, `l_pitch` |
| Left Yaw | `left_yaw`, `left_hand_yaw`, `l_yaw` |

Column names are **case-insensitive** (auto-lowercased). Missing columns default to `0.0`.

**Example CSV:**
```csv
timestamp,right_x,right_y,right_z,right_roll,right_pitch,right_yaw,left_x,left_y,left_z,left_roll,left_pitch,left_yaw
0.0,1.2,0.8,0.5,0.1,0.2,0.3,-1.2,0.8,0.5,0.1,0.2,0.3
0.016,1.3,0.9,0.6,0.15,0.25,0.35,-1.1,0.85,0.55,0.12,0.22,0.32
```

### Method 2: API Sync from Unreal Engine

**Endpoint:** `POST /vr_sessions/api_sync`

Authentication uses a simple API key (not Auth0):
- Header: `X-API-Key: <value of VR_API_KEY env var>`

```json
{
  "patient_id": 3,
  "name": "Therapy Session - Jan 1 2025",
  "frames": [
    {
      "timestamp": 0.0,
      "right_x": 1.2, "right_y": 0.8, "right_z": 0.5,
      "right_roll": 0.1, "right_pitch": 0.2, "right_yaw": 0.3,
      "left_x": -1.2, "left_y": 0.8, "left_z": 0.5,
      "left_roll": 0.1, "left_pitch": 0.2, "left_yaw": 0.3
    }
  ]
}
```

## Processing Logic

Location: `backend/controllers/vr_session.py`

1. **Parse input** - CSV/XLSX with flexible column mapping, or JSON from API
2. **Calculate duration** - `last_frame.timestamp - first_frame.timestamp`
3. **Create VRSession record** - Store metadata (name, source, duration, frame_count)
4. **Bulk insert VRFrame records** - `db.session.bulk_save_objects()` for performance
5. **Notify physician** - WebSocket `new_vr_session` event to the chat room

## Retrieval and Downsampling

**Get frames:** `GET /vr_sessions/<id>/frames?downsample=N`

The `downsample` parameter reduces the number of returned frames by selecting every Nth frame. This is useful for visualization when sessions have thousands of frames.

Example: `?downsample=10` returns every 10th frame.

## Related Files

| File | Purpose |
|------|---------|
| `backend/models/vr_session.py` | VRSession model |
| `backend/models/vr_frame.py` | VRFrame model |
| `backend/controllers/vr_session.py` | All VR session endpoints |
| `backend/models/user.py` | User model (has `vr_sessions` relationship) |

## Remaining Work

This feature is still in development. Areas that may need attention:

- [ ] Database migration file for `vr_sessions` and `vr_frames` tables
- [ ] Frontend VR session viewer component
- [ ] 3D visualization of controller paths
- [ ] Integration tests for VR session endpoints
- [ ] Authentication for the `/file_upload` endpoint
- [ ] Possible integration with inverse kinematics for joint angle estimation
- [ ] Connection to the existing motion data pipeline

## Future: OpenXR/Unreal Engine Integration

There's been discussion about using OpenXR with Unreal Engine to capture real-time controller data for upper-limb rehabilitation. The `api_sync` endpoint is designed for this use case. Key considerations:

- Unreal Engine would capture controller transforms at high frequency (~100Hz)
- Data would be sent via HTTP POST to `/vr_sessions/api_sync`
- Inverse kinematics could be used to estimate shoulder/elbow joint angles from hand positions
- The existing min/max analysis could be extended to VR-derived joint angles
