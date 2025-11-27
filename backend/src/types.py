"""Type definitions for Session Scribe backend.

This module defines the core data structures used throughout the inference pipeline.
All types use dataclasses for type safety and immutability where appropriate.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Any, Dict
import numpy as np
import numpy.typing as npt


@dataclass(frozen=True)
class WordTimestamp:
    """A single word with timing and probability information.

    Attributes:
        word: The transcribed word
        start: Start time in seconds (relative to segment start)
        end: End time in seconds (relative to segment start)
        probability: Model confidence for this word (0.0 to 1.0)
    """
    word: str
    start: float
    end: float
    probability: float

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "word": self.word,
            "start": self.start,
            "end": self.end,
            "probability": self.probability,
        }


@dataclass(frozen=True)
class TranscriptSegment:
    """A segment of transcribed text with timing information.

    Attributes:
        start: Start time in seconds (relative to session start)
        end: End time in seconds (relative to session start)
        text: Transcribed text content
        confidence: Model confidence score (0.0 to 1.0)
        words: Optional tuple of word-level timestamps
    """
    start: float
    end: float
    text: str
    confidence: float
    words: tuple = ()  # Tuple of WordTimestamp (frozen dataclass requires immutable default)

    def __post_init__(self):
        """Validate segment invariants."""
        if self.start < 0:
            raise ValueError(f"start must be >= 0, got {self.start}")
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must be > start ({self.start})")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"confidence must be in [0, 1], got {self.confidence}")

    @property
    def duration(self) -> float:
        """Duration of the segment in seconds."""
        return self.end - self.start

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "confidence": self.confidence,
            "words": [w.to_dict() for w in self.words] if self.words else [],
            "duration": self.duration,
        }


@dataclass(frozen=True)
class SpeakerSegment:
    """A segment representing speaker activity.

    Attributes:
        start: Start time in seconds (relative to session start)
        end: End time in seconds (relative to session start)
        speaker_id: Unique identifier for the speaker (e.g., "speaker_0")
    """
    start: float
    end: float
    speaker_id: str

    def __post_init__(self):
        """Validate segment invariants."""
        if self.start < 0:
            raise ValueError(f"start must be >= 0, got {self.start}")
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must be > start ({self.start})")
        if not self.speaker_id:
            raise ValueError("speaker_id cannot be empty")

    @property
    def duration(self) -> float:
        """Duration of the segment in seconds."""
        return self.end - self.start


@dataclass(frozen=True)
class AlignedSegment:
    """A transcript segment aligned with speaker information.

    This is the final output type that combines transcription with diarization.

    Attributes:
        start: Start time in seconds (relative to session start)
        end: End time in seconds (relative to session start)
        text: Transcribed text content
        speaker_id: Identifier of the speaker who said this text
        confidence: Transcription confidence score (0.0 to 1.0)
        is_overlap: True if multiple speakers were active during this segment
        is_final: True if this is a finalized segment, False for interim updates
    """
    start: float
    end: float
    text: str
    speaker_id: str
    confidence: float
    is_overlap: bool = False
    is_final: bool = True  # Default to final for backward compatibility

    def __post_init__(self):
        """Validate segment invariants."""
        if self.start < 0:
            raise ValueError(f"start must be >= 0, got {self.start}")
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must be > start ({self.start})")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"confidence must be in [0, 1], got {self.confidence}")
        if not self.speaker_id:
            raise ValueError("speaker_id cannot be empty")

    @property
    def duration(self) -> float:
        """Duration of the segment in seconds."""
        return self.end - self.start

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "speaker_id": self.speaker_id,
            "confidence": self.confidence,
            "is_overlap": self.is_overlap,
            "is_final": self.is_final,
            "duration": self.duration
        }


@dataclass
class AudioChunk:
    """A chunk of audio data with metadata.

    Attributes:
        data: Audio samples as numpy array (float32, mono)
        sample_rate: Sample rate in Hz (e.g., 16000)
        timestamp: Timestamp in seconds (relative to session start)
    """
    data: npt.NDArray[np.float32]
    sample_rate: int
    timestamp: float = 0.0

    def __post_init__(self):
        """Validate audio chunk."""
        if self.data.dtype != np.float32:
            raise ValueError(f"Audio data must be float32, got {self.data.dtype}")
        if self.sample_rate <= 0:
            raise ValueError(f"sample_rate must be > 0, got {self.sample_rate}")
        if self.timestamp < 0:
            raise ValueError(f"timestamp must be >= 0, got {self.timestamp}")

    @property
    def duration(self) -> float:
        """Duration of the audio chunk in seconds."""
        return len(self.data) / self.sample_rate


@dataclass
class ModelInfo:
    """Information about a loaded ML model.

    Attributes:
        name: Model name (e.g., "large-v2", "base.en")
        device: Device where model is loaded ("cuda", "cpu")
        compute_type: Quantization type ("int8", "float16", "float32")
        vram_usage_mb: Estimated VRAM usage in megabytes (None if CPU)
    """
    name: str
    device: str
    compute_type: str
    vram_usage_mb: Optional[float] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for logging/serialization."""
        return {
            "name": self.name,
            "device": self.device,
            "compute_type": self.compute_type,
            "vram_usage_mb": self.vram_usage_mb
        }


@dataclass
class PipelineConfig:
    """Configuration for the inference pipeline.

    All parameters have validation with min/max ranges to prevent
    invalid configurations that could cause performance issues.

    Attributes:
        vad_threshold: Speech detection confidence threshold (0.0-1.0)
        min_speech_duration_ms: Minimum speech duration to trigger processing (50-1000)
        min_silence_duration_ms: Silence duration to trigger buffer decode (50-500)
        min_silence_to_segment: Seconds of silence to end speech segment (0.1-2.0)
        min_speech_duration: Minimum speech length to transcribe (0.1-3.0)
        max_segment_duration: Force transcription after N seconds (2.0-30.0)
        inactivity_timeout: Flush pending audio after N seconds silence (1.0-10.0)
        interim_interval: Seconds between interim updates during speech (0.5-5.0)
        max_interim_duration: Cap interim transcription window (1.0-10.0)
        max_buffer_seconds: Maximum audio buffer size in seconds (10-60)
        overlap_threshold: Speaker overlap detection threshold (0.1-0.9)
    """

    # VAD Configuration
    vad_threshold: float = 0.5
    min_speech_duration_ms: int = 250
    min_silence_duration_ms: int = 200

    # Timing Configuration
    min_silence_to_segment: float = 0.3
    min_speech_duration: float = 0.5
    max_segment_duration: float = 5.0

    # Interim Update Configuration
    inactivity_timeout: float = 3.0
    interim_interval: float = 1.5
    max_interim_duration: float = 3.0

    # Buffer Configuration
    max_buffer_seconds: int = 30

    # Diarization Configuration
    overlap_threshold: float = 0.3

    def __post_init__(self) -> None:
        """Validate all configuration values are within acceptable ranges."""
        # VAD validation
        if not 0.0 <= self.vad_threshold <= 1.0:
            raise ValueError(
                f"vad_threshold must be in [0.0, 1.0], got {self.vad_threshold}"
            )
        if not 50 <= self.min_speech_duration_ms <= 1000:
            raise ValueError(
                f"min_speech_duration_ms must be in [50, 1000], got {self.min_speech_duration_ms}"
            )
        if not 50 <= self.min_silence_duration_ms <= 500:
            raise ValueError(
                f"min_silence_duration_ms must be in [50, 500], got {self.min_silence_duration_ms}"
            )

        # Timing validation
        if not 0.1 <= self.min_silence_to_segment <= 2.0:
            raise ValueError(
                f"min_silence_to_segment must be in [0.1, 2.0], got {self.min_silence_to_segment}"
            )
        if not 0.1 <= self.min_speech_duration <= 3.0:
            raise ValueError(
                f"min_speech_duration must be in [0.1, 3.0], got {self.min_speech_duration}"
            )
        if not 2.0 <= self.max_segment_duration <= 30.0:
            raise ValueError(
                f"max_segment_duration must be in [2.0, 30.0], got {self.max_segment_duration}"
            )

        # Interim validation
        if not 1.0 <= self.inactivity_timeout <= 10.0:
            raise ValueError(
                f"inactivity_timeout must be in [1.0, 10.0], got {self.inactivity_timeout}"
            )
        if not 0.5 <= self.interim_interval <= 5.0:
            raise ValueError(
                f"interim_interval must be in [0.5, 5.0], got {self.interim_interval}"
            )
        if not 1.0 <= self.max_interim_duration <= 10.0:
            raise ValueError(
                f"max_interim_duration must be in [1.0, 10.0], got {self.max_interim_duration}"
            )

        # Buffer validation
        if not 10 <= self.max_buffer_seconds <= 60:
            raise ValueError(
                f"max_buffer_seconds must be in [10, 60], got {self.max_buffer_seconds}"
            )

        # Diarization validation
        if not 0.1 <= self.overlap_threshold <= 0.9:
            raise ValueError(
                f"overlap_threshold must be in [0.1, 0.9], got {self.overlap_threshold}"
            )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PipelineConfig":
        """Create PipelineConfig from dictionary.

        Unknown keys are ignored for forward compatibility.
        Missing keys use default values.

        Args:
            data: Dictionary with configuration values

        Returns:
            PipelineConfig instance with values from dict (or defaults)
        """
        # Define valid fields
        valid_fields = {
            "vad_threshold",
            "min_speech_duration_ms",
            "min_silence_duration_ms",
            "min_silence_to_segment",
            "min_speech_duration",
            "max_segment_duration",
            "inactivity_timeout",
            "interim_interval",
            "max_interim_duration",
            "max_buffer_seconds",
            "overlap_threshold",
        }

        # Filter to only known keys
        filtered = {k: v for k, v in data.items() if k in valid_fields}

        return cls(**filtered)
