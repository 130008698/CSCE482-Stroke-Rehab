from flask import Blueprint, jsonify, request
from extensions import db, socket
from models.vr_session import VRSession
from models.vr_frame import VRFrame
from models.user import User
from models.chat import Chat
from auth import requires_auth
from datetime import datetime
from dotenv import load_dotenv
import csv
import io
import os

load_dotenv()

vr_sessions = Blueprint('vr_sessions', __name__, url_prefix='/vr_sessions')


def parse_csv_data(file_content, is_text=True):
    """Parse CSV content and return list of frame dicts."""
    if is_text:
        reader = csv.DictReader(io.StringIO(file_content))
    else:
        reader = csv.DictReader(io.TextIOWrapper(file_content, encoding='utf-8'))

    frames = []
    for row in reader:
        frame = {}
        # Map column names - support flexible naming
        col_map = {}
        for key in row.keys():
            col_map[key.strip().lower()] = key

        def get_val(names):
            for name in names:
                if name in col_map:
                    return float(row[col_map[name]])
            return 0.0

        frame['timestamp'] = get_val(['timestamp', 'time', 'game_time'])
        frame['right_x'] = get_val(['right_x', 'right_hand_x', 'rx'])
        frame['right_y'] = get_val(['right_y', 'right_hand_y', 'ry'])
        frame['right_z'] = get_val(['right_z', 'right_hand_z', 'rz'])
        frame['right_roll'] = get_val(['right_roll', 'right_hand_roll', 'r_roll'])
        frame['right_pitch'] = get_val(['right_pitch', 'right_hand_pitch', 'r_pitch'])
        frame['right_yaw'] = get_val(['right_yaw', 'right_hand_yaw', 'r_yaw'])
        frame['left_x'] = get_val(['left_x', 'left_hand_x', 'lx'])
        frame['left_y'] = get_val(['left_y', 'left_hand_y', 'ly'])
        frame['left_z'] = get_val(['left_z', 'left_hand_z', 'lz'])
        frame['left_roll'] = get_val(['left_roll', 'left_hand_roll', 'l_roll'])
        frame['left_pitch'] = get_val(['left_pitch', 'left_hand_pitch', 'l_pitch'])
        frame['left_yaw'] = get_val(['left_yaw', 'left_hand_yaw', 'l_yaw'])
        frames.append(frame)

    return frames


def parse_xlsx_data(file_stream):
    """Parse xlsx content and return list of frame dicts."""
    import openpyxl
    wb = openpyxl.load_workbook(file_stream, read_only=True)
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 2:
        return []

    headers = [str(h).strip().lower() if h else '' for h in rows[0]]

    def col_idx(names):
        for name in names:
            if name in headers:
                return headers.index(name)
        return None

    ts_idx = col_idx(['timestamp', 'time', 'game_time'])
    rx_idx = col_idx(['right_x', 'right_hand_x', 'rx'])
    ry_idx = col_idx(['right_y', 'right_hand_y', 'ry'])
    rz_idx = col_idx(['right_z', 'right_hand_z', 'rz'])
    rroll_idx = col_idx(['right_roll', 'right_hand_roll', 'r_roll'])
    rpitch_idx = col_idx(['right_pitch', 'right_hand_pitch', 'r_pitch'])
    ryaw_idx = col_idx(['right_yaw', 'right_hand_yaw', 'r_yaw'])
    lx_idx = col_idx(['left_x', 'left_hand_x', 'lx'])
    ly_idx = col_idx(['left_y', 'left_hand_y', 'ly'])
    lz_idx = col_idx(['left_z', 'left_hand_z', 'lz'])
    lroll_idx = col_idx(['left_roll', 'left_hand_roll', 'l_roll'])
    lpitch_idx = col_idx(['left_pitch', 'left_hand_pitch', 'l_pitch'])
    lyaw_idx = col_idx(['left_yaw', 'left_hand_yaw', 'l_yaw'])

    def safe_float(row, idx):
        if idx is None or idx >= len(row) or row[idx] is None:
            return 0.0
        return float(row[idx])

    frames = []
    for row in rows[1:]:
        if all(v is None for v in row):
            continue
        frames.append({
            'timestamp': safe_float(row, ts_idx),
            'right_x': safe_float(row, rx_idx),
            'right_y': safe_float(row, ry_idx),
            'right_z': safe_float(row, rz_idx),
            'right_roll': safe_float(row, rroll_idx),
            'right_pitch': safe_float(row, rpitch_idx),
            'right_yaw': safe_float(row, ryaw_idx),
            'left_x': safe_float(row, lx_idx),
            'left_y': safe_float(row, ly_idx),
            'left_z': safe_float(row, lz_idx),
            'left_roll': safe_float(row, lroll_idx),
            'left_pitch': safe_float(row, lpitch_idx),
            'left_yaw': safe_float(row, lyaw_idx),
        })

    wb.close()
    return frames


def store_session(name, source, patient_id, frames_data):
    """Create VRSession and VRFrame records from parsed frame data."""
    if not frames_data:
        return None, 'No frame data found in file'

    duration = frames_data[-1]['timestamp'] - frames_data[0]['timestamp']

    session = VRSession(
        name=name,
        source=source,
        duration_seconds=duration,
        frame_count=len(frames_data),
        patient_id=patient_id,
    )
    db.session.add(session)
    db.session.flush()

    frame_objects = []
    for f in frames_data:
        frame_objects.append(VRFrame(
            vr_session_id=session.id,
            timestamp=f['timestamp'],
            right_x=f['right_x'], right_y=f['right_y'], right_z=f['right_z'],
            right_roll=f['right_roll'], right_pitch=f['right_pitch'], right_yaw=f['right_yaw'],
            left_x=f['left_x'], left_y=f['left_y'], left_z=f['left_z'],
            left_roll=f['left_roll'], left_pitch=f['left_pitch'], left_yaw=f['left_yaw'],
        ))

    db.session.bulk_save_objects(frame_objects)
    db.session.commit()

    # Notify physician via WebSocket
    chat = db.session.scalars(db.select(Chat).filter_by(patient_id=patient_id)).first()
    if chat:
        session_dict = session.dict()
        session_dict['createdAt'] = str(session_dict.get('createdAt'))
        socket.emit('new_vr_session', data={'vr_session': session_dict}, to=chat.id)

    return session, None


# Upload xlsx/csv file
@vr_sessions.route('/upload', methods=['POST'])
@requires_auth(allowed_roles=['Patient', 'Physician'])
def upload_vr_session():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    patient_id = request.form.get('patient_id')

    if not patient_id:
        return jsonify({'error': 'Missing patient_id'}), 400

    patient = db.session.get(User, int(patient_id))
    if not patient or not patient.is_patient:
        return jsonify({'error': 'Patient not found'}), 404

    filename = file.filename.lower()

    try:
        if filename.endswith('.xlsx'):
            frames_data = parse_xlsx_data(file.stream)
        elif filename.endswith('.csv'):
            content = file.stream.read().decode('utf-8')
            frames_data = parse_csv_data(content)
        else:
            return jsonify({'error': 'Unsupported file format. Use .xlsx or .csv'}), 400
    except Exception as e:
        return jsonify({'error': f'Failed to parse file: {str(e)}'}), 400

    session, error = store_session(
        name=file.filename,
        source='upload',
        patient_id=int(patient_id),
        frames_data=frames_data,
    )

    if error:
        return jsonify({'error': error}), 400

    return jsonify(session.dict())


# Auto-sync from Unreal Engine
@vr_sessions.route('/api_sync', methods=['POST'])
def api_sync():
    api_key = request.headers.get('X-API-Key')
    expected_key = os.environ.get('VR_API_KEY')
    if not expected_key or api_key != expected_key:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Missing JSON body'}), 400

    patient_id = data.get('patient_id')
    frames_data = data.get('frames', [])
    name = data.get('name', f'VR Session {datetime.now().isoformat()}')

    if not patient_id:
        return jsonify({'error': 'Missing patient_id'}), 400

    patient = db.session.get(User, int(patient_id))
    if not patient or not patient.is_patient:
        return jsonify({'error': 'Patient not found'}), 404

    session, error = store_session(
        name=name,
        source='api_sync',
        patient_id=int(patient_id),
        frames_data=frames_data,
    )

    if error:
        return jsonify({'error': error}), 400

    return jsonify(session.dict())


# List sessions for a patient
@vr_sessions.route('/patient/<int:patient_id>', methods=['GET'])
@requires_auth(allowed_roles=['Patient', 'Physician'])
def get_patient_sessions(patient_id):
    sessions = db.session.query(VRSession).filter_by(
        patient_id=patient_id
    ).order_by(VRSession.createdAt.desc()).all()
    return jsonify([s.dict() for s in sessions])


# Get session by id
@vr_sessions.route('/<int:id>', methods=['GET'])
@requires_auth(allowed_roles=['Patient', 'Physician'])
def get_session(id):
    session = db.session.get(VRSession, id)
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    return jsonify(session.dict())


# Get frames for a session
@vr_sessions.route('/<int:id>/frames', methods=['GET'])
@requires_auth(allowed_roles=['Patient', 'Physician'])
def get_session_frames(id):
    session = db.session.get(VRSession, id)
    if not session:
        return jsonify({'error': 'Session not found'}), 404

    downsample = request.args.get('downsample', 1, type=int)
    downsample = max(1, downsample)

    frames = db.session.query(VRFrame).filter_by(
        vr_session_id=id
    ).order_by(VRFrame.timestamp).all()

    if downsample > 1:
        frames = frames[::downsample]

    return jsonify([f.dict() for f in frames])


# Delete session
@vr_sessions.route('/<int:id>', methods=['DELETE'])
@requires_auth(allowed_roles=['Patient', 'Physician'])
def delete_session(id):
    session = db.session.get(VRSession, id)
    if not session:
        return jsonify({'error': 'Session not found'}), 404

    db.session.delete(session)
    db.session.commit()
    return jsonify({'message': 'VR session deleted successfully'})
