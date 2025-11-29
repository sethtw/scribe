"""
Tests for WebSocket message types (client ↔ server protocol).

Following TDD methodology: tests written before implementation.
"""

import json
from datetime import datetime

import pytest

from src.websocket_types import (
    AudioChunk,
    ControlMessage,
    ConfigurationMessage,
    TranscriptSegment,
    SpeakerUpdate,
    StatusUpdate,
    ConfigurationAck,
    TelemetryUpdate,
    ClientMessage,
    ServerMessage,
    parse_client_message,
    parse_server_message,
)


class TestAudioChunk:
    """Tests for AudioChunk message (client → server)."""

    def test_create_audio_chunk(self):
        """AudioChunk can be instantiated with required fields."""
        chunk = AudioChunk(
            type="audio_chunk",
            sequence=1,
            timestamp=1234567890.0,
            audio_data="SGVsbG8gV29ybGQ=",  # base64 encoded
        )
        assert chunk.type == "audio_chunk"
        assert chunk.sequence == 1
        assert chunk.timestamp == 1234567890.0
        assert chunk.audio_data == "SGVsbG8gV29ybGQ="

    def test_audio_chunk_to_dict(self):
        """AudioChunk serializes to dictionary."""
        chunk = AudioChunk(
            type="audio_chunk",
            sequence=1,
            timestamp=1234567890.0,
            audio_data="SGVsbG8gV29ybGQ=",
        )
        data = chunk.to_dict()
        assert data["type"] == "audio_chunk"
        assert data["sequence"] == 1
        assert data["timestamp"] == 1234567890.0
        assert data["audio_data"] == "SGVsbG8gV29ybGQ="

    def test_audio_chunk_to_json(self):
        """AudioChunk serializes to JSON string."""
        chunk = AudioChunk(
            type="audio_chunk",
            sequence=1,
            timestamp=1234567890.0,
            audio_data="SGVsbG8gV29ybGQ=",
        )
        json_str = chunk.to_json()
        parsed = json.loads(json_str)
        assert parsed["type"] == "audio_chunk"
        assert parsed["sequence"] == 1

    def test_audio_chunk_from_dict(self):
        """AudioChunk deserializes from dictionary."""
        data = {
            "type": "audio_chunk",
            "sequence": 1,
            "timestamp": 1234567890.0,
            "audio_data": "SGVsbG8gV29ybGQ=",
        }
        chunk = AudioChunk.from_dict(data)
        assert chunk.sequence == 1
        assert chunk.audio_data == "SGVsbG8gV29ybGQ="


class TestControlMessage:
    """Tests for ControlMessage (client → server)."""

    def test_create_control_message(self):
        """ControlMessage can be instantiated."""
        msg = ControlMessage(
            type="control",
            action="start_recording",
            params={"sample_rate": 16000},
        )
        assert msg.type == "control"
        assert msg.action == "start_recording"
        assert msg.params["sample_rate"] == 16000

    def test_control_message_to_dict(self):
        """ControlMessage serializes to dictionary."""
        msg = ControlMessage(
            type="control",
            action="stop_recording",
            params={},
        )
        data = msg.to_dict()
        assert data["type"] == "control"
        assert data["action"] == "stop_recording"
        assert data["params"] == {}


class TestConfigurationMessage:
    """Tests for ConfigurationMessage (client → server)."""

    def test_create_configuration_message(self):
        """ConfigurationMessage can be instantiated."""
        msg = ConfigurationMessage(
            type="configuration",
            config={"vad_threshold": 0.7, "interim_interval": 1.0},
            apply_immediately=True,
        )
        assert msg.type == "configuration"
        assert msg.config["vad_threshold"] == 0.7
        assert msg.apply_immediately is True

    def test_configuration_message_to_dict(self):
        """ConfigurationMessage serializes to dictionary."""
        msg = ConfigurationMessage(
            type="configuration",
            config={"min_speech_duration": 0.8},
            apply_immediately=False,
        )
        data = msg.to_dict()
        assert data["type"] == "configuration"
        assert data["config"]["min_speech_duration"] == 0.8
        assert data["apply_immediately"] is False

    def test_configuration_message_to_json(self):
        """ConfigurationMessage serializes to JSON string."""
        msg = ConfigurationMessage(
            type="configuration",
            config={"vad_threshold": 0.6},
            apply_immediately=True,
        )
        json_str = msg.to_json()
        parsed = json.loads(json_str)
        assert parsed["type"] == "configuration"
        assert parsed["config"]["vad_threshold"] == 0.6

    def test_configuration_message_from_dict(self):
        """ConfigurationMessage deserializes from dictionary."""
        data = {
            "type": "configuration",
            "config": {"max_segment_duration": 10.0},
            "apply_immediately": True,
        }
        msg = ConfigurationMessage.from_dict(data)
        assert msg.config["max_segment_duration"] == 10.0
        assert msg.apply_immediately is True

    def test_configuration_message_from_dict_default_apply_immediately(self):
        """ConfigurationMessage defaults apply_immediately to True."""
        data = {
            "type": "configuration",
            "config": {"vad_threshold": 0.5},
        }
        msg = ConfigurationMessage.from_dict(data)
        assert msg.apply_immediately is True

    def test_configuration_message_empty_config(self):
        """ConfigurationMessage accepts empty config (use all defaults)."""
        msg = ConfigurationMessage(
            type="configuration",
            config={},
            apply_immediately=True,
        )
        assert msg.config == {}


class TestTranscriptSegment:
    """Tests for TranscriptSegment message (server → client)."""

    def test_create_transcript_segment(self):
        """TranscriptSegment can be instantiated."""
        segment = TranscriptSegment(
            type="transcript_segment",
            text="The rogue rolls for stealth.",
            speaker_id="speaker_0",
            start_time=0.0,
            end_time=2.5,
            confidence=0.95,
            is_final=True,
        )
        assert segment.type == "transcript_segment"
        assert segment.text == "The rogue rolls for stealth."
        assert segment.speaker_id == "speaker_0"
        assert segment.start_time == 0.0
        assert segment.end_time == 2.5
        assert segment.confidence == 0.95
        assert segment.is_final is True

    def test_transcript_segment_to_dict(self):
        """TranscriptSegment serializes to dictionary."""
        segment = TranscriptSegment(
            type="transcript_segment",
            text="Roll for initiative!",
            speaker_id="speaker_1",
            start_time=3.0,
            end_time=4.5,
            confidence=0.92,
            is_final=False,
        )
        data = segment.to_dict()
        assert data["text"] == "Roll for initiative!"
        assert data["speaker_id"] == "speaker_1"
        assert data["confidence"] == 0.92
        assert data["is_final"] is False

    def test_transcript_segment_from_dict(self):
        """TranscriptSegment deserializes from dictionary."""
        data = {
            "type": "transcript_segment",
            "text": "I cast fireball!",
            "speaker_id": "speaker_2",
            "start_time": 5.0,
            "end_time": 7.0,
            "confidence": 0.88,
            "is_final": True,
        }
        segment = TranscriptSegment.from_dict(data)
        assert segment.text == "I cast fireball!"
        assert segment.speaker_id == "speaker_2"
        assert segment.confidence == 0.88
        assert segment.is_final is True

    def test_transcript_segment_from_dict_defaults_is_final(self):
        """TranscriptSegment defaults is_final to True when missing."""
        data = {
            "type": "transcript_segment",
            "text": "Legacy message",
            "speaker_id": "speaker_0",
            "start_time": 0.0,
            "end_time": 1.0,
            "confidence": 0.9,
        }
        segment = TranscriptSegment.from_dict(data)
        assert segment.is_final is True  # Backward compatibility


class TestSpeakerUpdate:
    """Tests for SpeakerUpdate message (server → client)."""

    def test_create_speaker_update(self):
        """SpeakerUpdate can be instantiated."""
        update = SpeakerUpdate(
            type="speaker_update",
            speaker_id="speaker_0",
            name="Dungeon Master",
        )
        assert update.type == "speaker_update"
        assert update.speaker_id == "speaker_0"
        assert update.name == "Dungeon Master"

    def test_speaker_update_to_dict(self):
        """SpeakerUpdate serializes to dictionary."""
        update = SpeakerUpdate(
            type="speaker_update",
            speaker_id="speaker_1",
            name="Player 1",
        )
        data = update.to_dict()
        assert data["speaker_id"] == "speaker_1"
        assert data["name"] == "Player 1"


class TestStatusUpdate:
    """Tests for StatusUpdate message (server → client)."""

    def test_create_status_update(self):
        """StatusUpdate can be instantiated."""
        status = StatusUpdate(
            type="status_update",
            status="processing",
            message="Transcribing audio...",
        )
        assert status.type == "status_update"
        assert status.status == "processing"
        assert status.message == "Transcribing audio..."

    def test_status_update_error(self):
        """StatusUpdate can represent errors."""
        status = StatusUpdate(
            type="status_update",
            status="error",
            message="GPU memory exhausted",
        )
        assert status.status == "error"
        assert "GPU memory" in status.message

    def test_status_update_to_dict(self):
        """StatusUpdate serializes to dictionary."""
        status = StatusUpdate(
            type="status_update",
            status="connected",
            message="WebSocket connection established",
        )
        data = status.to_dict()
        assert data["status"] == "connected"
        assert data["message"] == "WebSocket connection established"


class TestConfigurationAck:
    """Tests for ConfigurationAck message (server → client)."""

    def test_create_configuration_ack_success(self):
        """ConfigurationAck can represent successful configuration."""
        ack = ConfigurationAck(
            type="configuration_ack",
            success=True,
            message="Configuration applied successfully",
            config={"vad_threshold": 0.7},
        )
        assert ack.type == "configuration_ack"
        assert ack.success is True
        assert ack.config["vad_threshold"] == 0.7

    def test_create_configuration_ack_failure(self):
        """ConfigurationAck can represent failed configuration."""
        ack = ConfigurationAck(
            type="configuration_ack",
            success=False,
            message="Invalid vad_threshold: must be in [0, 1]",
            config={},
        )
        assert ack.success is False
        assert "Invalid" in ack.message

    def test_configuration_ack_to_dict(self):
        """ConfigurationAck serializes to dictionary."""
        ack = ConfigurationAck(
            type="configuration_ack",
            success=True,
            message="OK",
            config={"interim_interval": 1.0},
        )
        data = ack.to_dict()
        assert data["type"] == "configuration_ack"
        assert data["success"] is True
        assert data["config"]["interim_interval"] == 1.0

    def test_configuration_ack_from_dict(self):
        """ConfigurationAck deserializes from dictionary."""
        data = {
            "type": "configuration_ack",
            "success": True,
            "message": "Applied",
            "config": {"vad_threshold": 0.5},
        }
        ack = ConfigurationAck.from_dict(data)
        assert ack.success is True
        assert ack.config["vad_threshold"] == 0.5


class TestTelemetryUpdate:
    """Tests for TelemetryUpdate message (server → client)."""

    def test_create_telemetry_update(self):
        """TelemetryUpdate can be instantiated."""
        update = TelemetryUpdate(
            type="telemetry_update",
            timestamp=1234567890.0,
            summary={
                "window_seconds": 30.0,
                "chunks_processed": 100,
                "avg_queue_wait_ms": 5.0,
                "avg_processing_ms": 150.0,
                "real_time_factor": 0.3,
            },
            recent_stages=[
                [{"stage": "vad", "duration_ms": 10.0}, {"stage": "asr", "duration_ms": 100.0}],
            ],
        )
        assert update.type == "telemetry_update"
        assert update.timestamp == 1234567890.0
        assert update.summary["chunks_processed"] == 100
        assert len(update.recent_stages) == 1

    def test_telemetry_update_to_dict(self):
        """TelemetryUpdate serializes to dictionary."""
        update = TelemetryUpdate(
            type="telemetry_update",
            timestamp=1234567890.0,
            summary={"real_time_factor": 0.25},
            recent_stages=[],
        )
        data = update.to_dict()
        assert data["type"] == "telemetry_update"
        assert data["timestamp"] == 1234567890.0
        assert data["summary"]["real_time_factor"] == 0.25

    def test_telemetry_update_to_json(self):
        """TelemetryUpdate serializes to JSON string."""
        update = TelemetryUpdate(
            type="telemetry_update",
            timestamp=1234567890.0,
            summary={"chunks_processed": 50},
            recent_stages=[],
        )
        json_str = update.to_json()
        parsed = json.loads(json_str)
        assert parsed["type"] == "telemetry_update"
        assert parsed["summary"]["chunks_processed"] == 50

    def test_telemetry_update_from_dict(self):
        """TelemetryUpdate deserializes from dictionary."""
        data = {
            "type": "telemetry_update",
            "timestamp": 1234567890.0,
            "summary": {
                "window_seconds": 30.0,
                "avg_processing_ms": 200.0,
            },
            "recent_stages": [
                [{"stage": "asr", "duration_ms": 150.0}],
            ],
        }
        update = TelemetryUpdate.from_dict(data)
        assert update.timestamp == 1234567890.0
        assert update.summary["avg_processing_ms"] == 200.0
        assert len(update.recent_stages) == 1

    def test_telemetry_update_from_dict_defaults(self):
        """TelemetryUpdate handles missing optional fields."""
        data = {
            "type": "telemetry_update",
            "timestamp": 1234567890.0,
        }
        update = TelemetryUpdate.from_dict(data)
        assert update.summary == {}
        assert update.recent_stages == []


class TestClientMessage:
    """Tests for ClientMessage union type parsing."""

    def test_parse_audio_chunk_message(self):
        """parse_client_message handles AudioChunk."""
        json_str = json.dumps({
            "type": "audio_chunk",
            "sequence": 1,
            "timestamp": 1234567890.0,
            "audio_data": "SGVsbG8=",
        })
        msg = parse_client_message(json_str)
        assert isinstance(msg, AudioChunk)
        assert msg.sequence == 1

    def test_parse_control_message(self):
        """parse_client_message handles ControlMessage."""
        json_str = json.dumps({
            "type": "control",
            "action": "start_recording",
            "params": {},
        })
        msg = parse_client_message(json_str)
        assert isinstance(msg, ControlMessage)
        assert msg.action == "start_recording"

    def test_parse_configuration_message(self):
        """parse_client_message handles ConfigurationMessage."""
        json_str = json.dumps({
            "type": "configuration",
            "config": {"vad_threshold": 0.6},
            "apply_immediately": True,
        })
        msg = parse_client_message(json_str)
        assert isinstance(msg, ConfigurationMessage)
        assert msg.config["vad_threshold"] == 0.6

    def test_parse_unknown_client_message_type(self):
        """parse_client_message rejects unknown types."""
        json_str = json.dumps({"type": "unknown_type"})
        with pytest.raises(ValueError, match="Unknown client message type"):
            parse_client_message(json_str)

    def test_parse_malformed_json(self):
        """parse_client_message rejects malformed JSON."""
        with pytest.raises(json.JSONDecodeError):
            parse_client_message("not valid json")


class TestServerMessage:
    """Tests for ServerMessage union type parsing."""

    def test_parse_transcript_segment_message(self):
        """parse_server_message handles TranscriptSegment."""
        json_str = json.dumps({
            "type": "transcript_segment",
            "text": "Hello",
            "speaker_id": "speaker_0",
            "start_time": 0.0,
            "end_time": 1.0,
            "confidence": 0.95,
        })
        msg = parse_server_message(json_str)
        assert isinstance(msg, TranscriptSegment)
        assert msg.text == "Hello"

    def test_parse_speaker_update_message(self):
        """parse_server_message handles SpeakerUpdate."""
        json_str = json.dumps({
            "type": "speaker_update",
            "speaker_id": "speaker_0",
            "name": "DM",
        })
        msg = parse_server_message(json_str)
        assert isinstance(msg, SpeakerUpdate)
        assert msg.name == "DM"

    def test_parse_status_update_message(self):
        """parse_server_message handles StatusUpdate."""
        json_str = json.dumps({
            "type": "status_update",
            "status": "processing",
            "message": "Transcribing...",
        })
        msg = parse_server_message(json_str)
        assert isinstance(msg, StatusUpdate)
        assert msg.status == "processing"

    def test_parse_configuration_ack_message(self):
        """parse_server_message handles ConfigurationAck."""
        json_str = json.dumps({
            "type": "configuration_ack",
            "success": True,
            "message": "Configuration applied",
            "config": {"vad_threshold": 0.7},
        })
        msg = parse_server_message(json_str)
        assert isinstance(msg, ConfigurationAck)
        assert msg.success is True
        assert msg.config["vad_threshold"] == 0.7

    def test_parse_telemetry_update_message(self):
        """parse_server_message handles TelemetryUpdate."""
        json_str = json.dumps({
            "type": "telemetry_update",
            "timestamp": 1234567890.0,
            "summary": {"chunks_processed": 100, "real_time_factor": 0.3},
            "recent_stages": [],
        })
        msg = parse_server_message(json_str)
        assert isinstance(msg, TelemetryUpdate)
        assert msg.timestamp == 1234567890.0
        assert msg.summary["chunks_processed"] == 100

    def test_parse_unknown_server_message_type(self):
        """parse_server_message rejects unknown types."""
        json_str = json.dumps({"type": "unknown_type"})
        with pytest.raises(ValueError, match="Unknown server message type"):
            parse_server_message(json_str)


class TestSchemaVersioning:
    """Tests for forward compatibility (schema versioning)."""

    def test_audio_chunk_ignores_extra_fields(self):
        """AudioChunk from_dict ignores unknown fields (forward compatibility)."""
        data = {
            "type": "audio_chunk",
            "sequence": 1,
            "timestamp": 1234567890.0,
            "audio_data": "SGVsbG8=",
            "future_field": "should_be_ignored",
        }
        chunk = AudioChunk.from_dict(data)
        assert chunk.sequence == 1
        # Should not raise error due to unknown field

    def test_transcript_segment_ignores_extra_fields(self):
        """TranscriptSegment from_dict ignores unknown fields."""
        data = {
            "type": "transcript_segment",
            "text": "Hello",
            "speaker_id": "speaker_0",
            "start_time": 0.0,
            "end_time": 1.0,
            "confidence": 0.95,
            "new_feature": "future_value",
        }
        segment = TranscriptSegment.from_dict(data)
        assert segment.text == "Hello"
        # Should not raise error
