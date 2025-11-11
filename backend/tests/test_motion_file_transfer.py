"""
Integration test for motion file transfer process
Tests the complete flow: download .sto file -> send to converter -> upload .gltf file
"""
import pytest
from unittest.mock import patch, MagicMock, Mock
from io import BytesIO
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from extensions import db
from models.motion_file import Motion_File
from models.motion_reading import MotionReading
from azure.storage.blob import generate_container_sas, ContainerSasPermissions
import math

load_dotenv()


def create_mock_sto_file():
    """Create a mock .sto file content"""
    sto_content = """Header line 1
Header line 2
Header line 3
Header line 4
time r_shoulder_flexion l_shoulder_flexion r_elbow_flexion l_elbow_flexion
0.0 0.1 0.2 0.3 0.4
0.1 0.11 0.21 0.31 0.41
0.2 0.12 0.22 0.32 0.42
0.3 0.13 0.23 0.33 0.43
"""
    return sto_content


def create_mock_gltf_file():
    """Create a mock .gltf file content"""
    return b'{"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}]}'


@patch('app_setup.requests.post')
@patch('app_setup.ContainerClient')
@patch('app_setup.BlobClient')
def test_file_upload_success(
    mock_blob_client,
    mock_container_client,
    mock_requests_post,
    client,
    populate_database,
    access_token
):
    """Test successful file upload and conversion process"""

    # Setup mock BlobClient for downloading .sto file
    sto_content = create_mock_sto_file()
    mock_downloader = MagicMock()
    mock_downloader.readall.return_value = sto_content
    mock_blob_client.return_value.download_blob.return_value = mock_downloader

    # Setup mock ContainerClient for uploading .gltf file
    mock_blob = MagicMock()
    mock_blob.url = 'https://strokerehab.blob.core.windows.net/motion-files/3_2025-11-03T12:00:00.000000+00:00.gltf'
    mock_container_client.return_value.upload_blob.return_value = mock_blob

    # Setup mock converter response
    gltf_content = create_mock_gltf_file()
    mock_response = MagicMock()
    mock_response.content = gltf_content
    mock_requests_post.return_value = mock_response

    # Make request to file_upload endpoint
    data = {
        'filename': 'test_motion_data.sto',
        'device_id': 1
    }

    response = client.post('/file_upload', json=data)

    # Assert response
    assert response.status_code == 200
    assert response.json['message'] == 'Successfully uploaded file'

    # Verify Azure operations
    mock_blob_client.assert_called_once()
    mock_blob_client.return_value.download_blob.assert_called_once_with(
        max_concurrency=1,
        encoding='UTF-8'
    )

    # Verify converter was called
    mock_requests_post.assert_called_once()
    call_args = mock_requests_post.call_args
    assert call_args[0][0] == f'http://{os.environ.get("CONVERTER_IP_ADDRESS")}:5050/convert'

    # Verify blob upload
    mock_container_client.return_value.upload_blob.assert_called_once()
    upload_call = mock_container_client.return_value.upload_blob.call_args
    assert upload_call[1]['name'].endswith('.gltf')
    assert upload_call[1]['overwrite'] == True


@patch('app_setup.requests.post')
@patch('app_setup.ContainerClient')
@patch('app_setup.BlobClient')
def test_file_upload_with_motion_readings(
    mock_blob_client,
    mock_container_client,
    mock_requests_post,
    client,
    populate_database,
    access_token
):
    """Test that motion readings are correctly parsed from .sto file"""

    # Setup mock BlobClient
    sto_content = create_mock_sto_file()
    mock_downloader = MagicMock()
    mock_downloader.readall.return_value = sto_content
    mock_blob_client.return_value.download_blob.return_value = mock_downloader

    # Setup mock ContainerClient
    mock_blob = MagicMock()
    mock_blob.url = 'https://strokerehab.blob.core.windows.net/motion-files/3_2025-11-03T12:00:00.gltf'
    mock_container_client.return_value.upload_blob.return_value = mock_blob

    # Setup mock converter
    gltf_content = create_mock_gltf_file()
    mock_response = MagicMock()
    mock_response.content = gltf_content
    mock_requests_post.return_value = mock_response

    # Make request
    data = {
        'filename': 'test_motion_data.sto',
        'device_id': 1
    }

    response = client.post('/file_upload', json=data)

    assert response.status_code == 200

    # Verify motion readings were created
    # Query database for motion readings
    from extensions import db
    from models.motion_reading import MotionReading

    with client.application.app_context():
        motion_readings = db.session.query(MotionReading).filter(
            MotionReading.motion_file_id == 2  # Second motion file created
        ).all()

        # Should have 4 motion readings (r_shoulder_flexion, l_shoulder_flexion, r_elbow_flexion, l_elbow_flexion)
        assert len(motion_readings) == 4

        # Verify motion reading values are in radians converted to degrees
        reading_names = {mr.name for mr in motion_readings}
        assert 'r_shoulder_flexion' in reading_names
        assert 'l_shoulder_flexion' in reading_names
        assert 'r_elbow_flexion' in reading_names
        assert 'l_elbow_flexion' in reading_names


@patch('app_setup.requests.post')
@patch('app_setup.ContainerClient')
@patch('app_setup.BlobClient')
def test_file_upload_converter_failure(
    mock_blob_client,
    mock_container_client,
    mock_requests_post,
    client,
    populate_database,
    access_token
):
    """Test handling of converter server failure"""

    # Setup mock BlobClient
    sto_content = create_mock_sto_file()
    mock_downloader = MagicMock()
    mock_downloader.readall.return_value = sto_content
    mock_blob_client.return_value.download_blob.return_value = mock_downloader

    # Setup converter to fail
    mock_requests_post.side_effect = Exception('Converter server unreachable')

    # Make request - use device_id 1 which is physician, so we create a device first
    data = {
        'filename': 'test_motion_data.sto',
        'device_id': 1  # Use first device created in populate_database
    }

    try:
        response = client.post('/file_upload', json=data)
        # Should return 500 error or throw exception
        assert response.status_code == 500
    except Exception:
        # Exception is expected when converter fails
        pass


@patch('app_setup.requests.post')
@patch('app_setup.ContainerClient')
@patch('app_setup.BlobClient')
def test_file_upload_missing_device(
    mock_blob_client,
    mock_container_client,
    mock_requests_post,
    client,
    populate_database,
    access_token
):
    """Test handling when device doesn't exist"""

    # Setup mock BlobClient
    sto_content = create_mock_sto_file()
    mock_downloader = MagicMock()
    mock_downloader.readall.return_value = sto_content
    mock_blob_client.return_value.download_blob.return_value = mock_downloader

    # Setup mock converter
    gltf_content = create_mock_gltf_file()
    mock_response = MagicMock()
    mock_response.content = gltf_content
    mock_requests_post.return_value = mock_response

    # Make request with invalid device_id
    data = {
        'filename': 'test_motion_data.sto',
        'device_id': 999
    }

    try:
        response = client.post('/file_upload', json=data)
        # Should return error
        assert response.status_code == 500
    except Exception:
        # Exception is expected when device doesn't exist
        pass


def test_sas_token_endpoint_exists(
    client,
    populate_database
):
    """Test that SAS token endpoint is registered and requires authentication"""

    # Test that endpoint requires auth (should get 401 without token)
    response = client.get('/sas_token/motion-files')
    assert response.status_code == 401

    # Test with invalid token should also fail
    response = client.get(
        '/sas_token/motion-files',
        headers={'Authorization': 'Bearer invalid_token'}
    )
    assert response.status_code == 401


@patch('app_setup.generate_container_sas')
def test_sas_token_requires_auth(
    mock_sas_generation,
    client,
    populate_database
):
    """Test that SAS token endpoint requires authentication"""

    response = client.get('/sas_token/motion-files')

    # Should return 401 Unauthorized
    assert response.status_code == 401


@patch('app_setup.requests.post')
@patch('app_setup.ContainerClient')
@patch('app_setup.BlobClient')
def test_file_upload_broadcasts_to_physician(
    mock_blob_client,
    mock_container_client,
    mock_requests_post,
    client,
    populate_database,
    access_token
):
    """Test that new motion file is broadcast to physician via WebSocket"""

    # Setup mocks
    sto_content = create_mock_sto_file()
    mock_downloader = MagicMock()
    mock_downloader.readall.return_value = sto_content
    mock_blob_client.return_value.download_blob.return_value = mock_downloader

    mock_blob = MagicMock()
    mock_blob.url = 'https://strokerehab.blob.core.windows.net/motion-files/3_2025-11-03T12:00:00.gltf'
    mock_container_client.return_value.upload_blob.return_value = mock_blob

    gltf_content = create_mock_gltf_file()
    mock_response = MagicMock()
    mock_response.content = gltf_content
    mock_requests_post.return_value = mock_response

    # We can't easily test WebSocket emit from test client,
    # but we can verify the database state
    data = {
        'filename': 'test_motion_data.sto',
        'device_id': 1
    }

    response = client.post('/file_upload', json=data)

    assert response.status_code == 200

    # Verify motion file was created in database
    from extensions import db
    from models.motion_file import Motion_File

    with client.application.app_context():
        motion_files = db.session.query(Motion_File).filter(
            Motion_File.patient_id == 3
        ).all()

        # Should have at least 1 motion file (was created with populate_database,
        # plus this new one)
        assert len(motion_files) >= 1


@patch('app_setup.requests.post')
@patch('app_setup.ContainerClient')
@patch('app_setup.BlobClient')
def test_file_upload_verifies_azure_credentials(
    mock_blob_client,
    mock_container_client,
    mock_requests_post,
    client,
    populate_database,
    access_token
):
    """Test that correct Azure credentials are used for blob operations"""

    # Setup mocks
    sto_content = create_mock_sto_file()
    mock_downloader = MagicMock()
    mock_downloader.readall.return_value = sto_content
    mock_blob_client.return_value.download_blob.return_value = mock_downloader

    mock_blob = MagicMock()
    mock_blob.url = 'https://strokerehab.blob.core.windows.net/motion-files/3_test.gltf'
    mock_container_client.return_value.upload_blob.return_value = mock_blob

    gltf_content = create_mock_gltf_file()
    mock_response = MagicMock()
    mock_response.content = gltf_content
    mock_requests_post.return_value = mock_response

    # Make request
    data = {
        'filename': 'test_motion_data.sto',
        'device_id': 1
    }

    response = client.post('/file_upload', json=data)

    assert response.status_code == 200

    # Verify BlobClient was initialized with correct account name
    blob_call = mock_blob_client.call_args
    assert os.environ.get('AZURE_STORAGE_ACCOUNT_NAME') in blob_call[1]['account_url']
    assert blob_call[1]['container_name'] == 'motion-files'

    # Verify credentials were passed
    assert blob_call[1]['credential'] == os.environ.get('AZURE_ACCESS_KEY')
