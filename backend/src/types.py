"""Type definitions for Session Scribe backend.

This module defines the core data structures used throughout the inference pipeline.
All types use dataclasses for type safety and immutability where appropriate.
"""

from dataclasses import dataclass, field
from typing import List, Optional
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
