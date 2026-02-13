"""
Tests for batch transcription API endpoints.

Tests file upload, job status retrieval, and error handling.
"""

import pytest
import os
from pathlib import Path
from fastapi.testclient import TestClient
from src.websocket_server import app
from src.batch_api import jobs


@pytest.fixture(autouse=True)
def clear_jobs():
    """Clear jobs dictionary before each test."""
    jobs.clear()
    yield
    jobs.clear()


@pytest.fixture
def client():
    """Create FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def sample_audio_file():
    """Path to sample audio file for testing."""
    # Use the test audio file from the test_audio directory
    test_audio_path = Path(__file__).parent.parent / "test_audio" / "sample.wav"

    if not test_audio_path.exists():
        pytest.skip(f"Sample audio file not found: {test_audio_path}")

    return test_audio_path


def test_upload_success(client, sample_audio_file):
    """Test successful file upload and transcription."""
    # Upload file
    with open(sample_audio_file, "rb") as f:
        response = client.post(
            "/api/batch/transcribe",
            files={"file": ("sample.wav", f, "audio/wav")},
            data={
                "model_size": "tiny",  # Use tiny for fast testing
                "enable_vad": "true",
                "enable_diarization": "false",  # Disable for speed
                "initial_prompt": "",
                "language": "en",
            },
        )

    # Check response
    assert response.status_code == 202
    data = response.json()

    # Validate response structure
    assert "job_id" in data
    assert data["filename"] == "sample.wav"
    assert data["status"] in ["queued", "loading_audio", "loading_model", "transcribing", "completed", "failed"]
    assert "config" in data
    assert data["config"]["model_size"] == "tiny"

    # If completed, check for results
    if data["status"] == "completed":
        assert data["result"] is not None
        assert isinstance(data["result"], list)
        assert data["audio_duration_seconds"] is not None
        assert data["processing_time_seconds"] is not None
        assert data["rtf"] is not None


def test_upload_invalid_format(client, tmp_path):
    """Test rejection of non-audio file."""
    # Create a text file
    test_file = tmp_path / "test.txt"
    test_file.write_text("This is not an audio file")

    # Try to upload
    with open(test_file, "rb") as f:
        response = client.post(
            "/api/batch/transcribe",
            files={"file": ("test.txt", f, "text/plain")},
            data={
                "model_size": "tiny",
                "enable_vad": "true",
                "enable_diarization": "false",
                "initial_prompt": "",
                "language": "en",
            },
        )

    # Should reject
    assert response.status_code == 400
    assert "Invalid file format" in response.json()["detail"]


def test_upload_invalid_model(client, sample_audio_file):
    """Test rejection of invalid model size."""
    with open(sample_audio_file, "rb") as f:
        response = client.post(
            "/api/batch/transcribe",
            files={"file": ("sample.wav", f, "audio/wav")},
            data={
                "model_size": "invalid-model",
                "enable_vad": "true",
                "enable_diarization": "false",
                "initial_prompt": "",
                "language": "en",
            },
        )

    # Should reject
    assert response.status_code == 400
    assert "Invalid model" in response.json()["detail"]


def test_get_job_status(client, sample_audio_file):
    """Test retrieving job status."""
    # First, create a job
    with open(sample_audio_file, "rb") as f:
        upload_response = client.post(
            "/api/batch/transcribe",
            files={"file": ("sample.wav", f, "audio/wav")},
            data={
                "model_size": "tiny",
                "enable_vad": "true",
                "enable_diarization": "false",
                "initial_prompt": "",
                "language": "en",
            },
        )

    assert upload_response.status_code == 202
    job_id = upload_response.json()["job_id"]

    # Get job status
    status_response = client.get(f"/api/batch/jobs/{job_id}")

    assert status_response.status_code == 200
    data = status_response.json()
    assert data["job_id"] == job_id
    assert "status" in data


def test_get_job_not_found(client):
    """Test 404 for non-existent job."""
    response = client.get("/api/batch/jobs/nonexistent-job-id")

    assert response.status_code == 404
    assert "Job not found" in response.json()["detail"]


def test_delete_job(client, sample_audio_file):
    """Test job deletion."""
    # First, create a job
    with open(sample_audio_file, "rb") as f:
        upload_response = client.post(
            "/api/batch/transcribe",
            files={"file": ("sample.wav", f, "audio/wav")},
            data={
                "model_size": "tiny",
                "enable_vad": "true",
                "enable_diarization": "false",
                "initial_prompt": "",
                "language": "en",
            },
        )

    assert upload_response.status_code == 202
    job_id = upload_response.json()["job_id"]

    # Delete job
    delete_response = client.delete(f"/api/batch/jobs/{job_id}")
    assert delete_response.status_code == 200

    # Verify job is gone
    status_response = client.get(f"/api/batch/jobs/{job_id}")
    assert status_response.status_code == 404


def test_delete_job_not_found(client):
    """Test 404 when deleting non-existent job."""
    response = client.delete("/api/batch/jobs/nonexistent-job-id")

    assert response.status_code == 404
    assert "Job not found" in response.json()["detail"]


def test_batch_config_validation(client, sample_audio_file):
    """Test that batch configuration is properly validated."""
    with open(sample_audio_file, "rb") as f:
        response = client.post(
            "/api/batch/transcribe",
            files={"file": ("sample.wav", f, "audio/wav")},
            data={
                "model_size": "tiny",
                "enable_vad": "true",
                "enable_diarization": "true",
                "initial_prompt": "Test prompt",
                "language": "en",
            },
        )

    assert response.status_code == 202
    data = response.json()

    # Verify config is stored correctly
    config = data["config"]
    assert config["model_size"] == "tiny"
    assert config["enable_vad"] is True
    assert config["enable_diarization"] is True
    assert config["initial_prompt"] == "Test prompt"
    assert config["language"] == "en"
