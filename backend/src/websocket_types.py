"""
WebSocket message types for Session Scribe.

Defines the bidirectional protocol between frontend (React) and backend (FastAPI):
- Client → Server: AudioChunk, ControlMessage, ConfigurationMessage
- Server → Client: TranscriptSegment, SpeakerUpdate, StatusUpdate, ConfigurationAck, TelemetryUpdate

All messages are JSON-serialized with a 'type' field for discriminated unions.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from typing import Any, Union


# ============================================================================
# Client → Server Messages
# ============================================================================


@dataclass
class AudioChunk:
    """
    Audio data chunk sent from client to server.

    Contains base64-encoded audio data (Opus-encoded WebM from MediaRecorder),
    sequence number for reordering, and timestamp for synchronization.
    """

    type: str  # Always "audio_chunk"
    sequence: int  # Monotonically increasing sequence number
    timestamp: float  # Client-side timestamp (epoch seconds)
    audio_data: str  # Base64-encoded audio bytes

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AudioChunk:
        """
        Create AudioChunk from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            sequence=data["sequence"],
            timestamp=data["timestamp"],
            audio_data=data["audio_data"],
        )


@dataclass
class ControlMessage:
    """
    Control message sent from client to server.

    Used for session control (start/stop recording, configuration changes).
    """

    type: str  # Always "control"
    action: str  # Action name: "start_recording", "stop_recording", etc.
    params: dict[str, Any]  # Action-specific parameters

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ControlMessage:
        """
        Create ControlMessage from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            action=data["action"],
            params=data.get("params", {}),
        )


@dataclass
class ConfigurationMessage:
    """
    Pipeline configuration message sent from client to server.

    Allows the frontend to configure pipeline parameters like VAD threshold,
    segment timing, and interim update frequency.
    """

    type: str  # Always "configuration"
    config: dict[str, Any]  # Configuration key-value pairs (see PipelineConfig)
    apply_immediately: bool  # Whether to apply during active recording

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ConfigurationMessage":
        """
        Create ConfigurationMessage from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            config=data.get("config", {}),
            apply_immediately=data.get("apply_immediately", True),
        )


# Union type for all client messages
ClientMessage = Union[AudioChunk, ControlMessage, ConfigurationMessage]


def parse_client_message(json_str: str) -> ClientMessage:
    """
    Parse JSON string into appropriate client message type.

    Args:
        json_str: JSON-encoded message string

    Returns:
        AudioChunk, ControlMessage, or ConfigurationMessage based on 'type' field

    Raises:
        ValueError: If message type is unknown
        json.JSONDecodeError: If JSON is malformed
    """
    data = json.loads(json_str)
    msg_type = data.get("type")

    if msg_type == "audio_chunk":
        return AudioChunk.from_dict(data)
    elif msg_type == "control":
        return ControlMessage.from_dict(data)
    elif msg_type == "configuration":
        return ConfigurationMessage.from_dict(data)
    else:
        raise ValueError(f"Unknown client message type: {msg_type}")


# ============================================================================
# Server → Client Messages
# ============================================================================


@dataclass
class TranscriptSegment:
    """
    Transcript segment sent from server to client.

    Contains transcribed text with speaker identification and timing information.
    Includes stability state from Local Agreement algorithm.
    """

    type: str  # Always "transcript_segment"
    text: str  # Transcribed text
    speaker_id: str  # Speaker identifier (e.g., "speaker_0")
    start_time: float  # Segment start time (seconds from session start)
    end_time: float  # Segment end time (seconds from session start)
    confidence: float  # ASR confidence score (0.0 - 1.0)
    is_final: bool  # True if segment is finalized, False if interim/hypothesis
    stability: str = "stable"  # Local Agreement state: "stable" or "tentative"

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TranscriptSegment:
        """
        Create TranscriptSegment from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            text=data["text"],
            speaker_id=data["speaker_id"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            confidence=data["confidence"],
            is_final=data.get("is_final", True),  # Default to True for backward compat
            stability=data.get("stability", "stable"),  # Default to stable for backward compat
        )


@dataclass
class SpeakerUpdate:
    """
    Speaker metadata update sent from server to client.

    Used to inform client about detected speakers or speaker name changes.
    """

    type: str  # Always "speaker_update"
    speaker_id: str  # Speaker identifier (e.g., "speaker_0")
    name: str  # Human-readable speaker name

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SpeakerUpdate:
        """
        Create SpeakerUpdate from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            speaker_id=data["speaker_id"],
            name=data["name"],
        )


@dataclass
class StatusUpdate:
    """
    Status update sent from server to client.

    Used for connection status, processing status, errors, and warnings.
    """

    type: str  # Always "status_update"
    status: str  # Status code: "connected", "processing", "error", etc.
    message: str  # Human-readable status message

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StatusUpdate:
        """
        Create StatusUpdate from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            status=data["status"],
            message=data["message"],
        )


@dataclass
class ConfigurationAck:
    """
    Configuration acknowledgment sent from server to client.

    Confirms whether the configuration was applied successfully or reports errors.
    """

    type: str  # Always "configuration_ack"
    success: bool  # True if configuration was applied successfully
    message: str  # Human-readable status message
    config: dict[str, Any]  # The applied configuration (may differ from requested)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ConfigurationAck":
        """
        Create ConfigurationAck from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            success=data["success"],
            message=data["message"],
            config=data.get("config", {}),
        )


@dataclass
class TelemetryUpdate:
    """
    Performance telemetry update sent from server to client.

    Contains rolling summary of pipeline performance metrics for real-time
    monitoring and performance tuning.
    """

    type: str  # Always "telemetry_update"
    timestamp: float  # Server timestamp when telemetry was collected
    summary: dict[str, Any]  # TelemetrySummary as dictionary
    recent_stages: list[list[dict[str, Any]]]  # Last N chunks' stage breakdowns

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TelemetryUpdate":
        """
        Create TelemetryUpdate from dictionary.

        Ignores unknown fields for forward compatibility.
        """
        return cls(
            type=data["type"],
            timestamp=data["timestamp"],
            summary=data.get("summary", {}),
            recent_stages=data.get("recent_stages", []),
        )


# Union type for all server messages
ServerMessage = Union[TranscriptSegment, SpeakerUpdate, StatusUpdate, ConfigurationAck, TelemetryUpdate]


def parse_server_message(json_str: str) -> ServerMessage:
    """
    Parse JSON string into appropriate server message type.

    Args:
        json_str: JSON-encoded message string

    Returns:
        TranscriptSegment, SpeakerUpdate, StatusUpdate, ConfigurationAck,
        or TelemetryUpdate based on 'type' field

    Raises:
        ValueError: If message type is unknown
        json.JSONDecodeError: If JSON is malformed
    """
    data = json.loads(json_str)
    msg_type = data.get("type")

    if msg_type == "transcript_segment":
        return TranscriptSegment.from_dict(data)
    elif msg_type == "speaker_update":
        return SpeakerUpdate.from_dict(data)
    elif msg_type == "status_update":
        return StatusUpdate.from_dict(data)
    elif msg_type == "configuration_ack":
        return ConfigurationAck.from_dict(data)
    elif msg_type == "telemetry_update":
        return TelemetryUpdate.from_dict(data)
    else:
        raise ValueError(f"Unknown server message type: {msg_type}")
