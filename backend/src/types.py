"""Type definitions for Session Scribe backend.

This module defines the core data structures used throughout the inference pipeline.
All types use dataclasses for type safety and immutability where appropriate.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Any, Dict, Literal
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


# Stability states for Local Agreement algorithm
StabilityState = Literal["stable", "tentative"]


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
        stability: Local Agreement stability state ("stable" or "tentative")
    """
    start: float
    end: float
    text: str
    speaker_id: str
    confidence: float
    is_overlap: bool = False
    is_final: bool = True  # Default to final for backward compatibility
    stability: StabilityState = "stable"  # Default to stable for backward compatibility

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
            "stability": self.stability,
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


# Valid model sizes for Whisper
VALID_MODEL_SIZES = {"tiny.en", "base.en", "small.en", "medium.en", "large-v2", "large-v3"}
VALID_DEVICES = {"auto", "cuda", "cpu"}
VALID_COMPUTE_TYPES = {"int8", "float16", "float32"}
VALID_INFERENCE_MODES = {"vad_gated", "sliding_window", "batch_30s"}


@dataclass
class PipelineConfig:
    """Configuration for the inference pipeline.

    All parameters have validation with min/max ranges to prevent
    invalid configurations that could cause performance issues.

    Attributes:
        model_size: Whisper model size (tiny.en, base.en, small.en, medium.en, large-v2, large-v3)
        device: Compute device (auto, cuda, cpu)
        compute_type: Quantization type (int8, float16, float32)
        vad_threshold: Speech detection confidence threshold (0.0-1.0)
        min_speech_duration_ms: Minimum speech duration to trigger processing (50-1000)
        min_silence_duration_ms: Silence duration to trigger buffer decode (50-500)
        speech_pad_ms: Padding around speech segments (0-200)
        min_silence_to_segment: Seconds of silence to end speech segment (0.1-2.0)
        min_speech_duration: Minimum speech length to transcribe (0.1-3.0)
        max_segment_duration: Force transcription after N seconds (2.0-30.0)
        inactivity_timeout: Flush pending audio after N seconds silence (1.0-10.0)
        interim_interval: Seconds between interim updates during speech (0.5-5.0)
        max_interim_duration: Cap interim transcription window (1.0-10.0)
        max_buffer_seconds: Maximum audio buffer size in seconds (10-60)
        overlap_threshold: Speaker overlap detection threshold (0.1-0.9)
        inference_mode: Inference trigger mode (vad_gated or sliding_window)
        inference_step_seconds: Sliding window step size in seconds (0.5-5.0)
        transcription_window_seconds: Audio window to transcribe per step (2.0-15.0)
        min_window_seconds: Minimum window for initial output (1.0-8.0)
        context_retention_seconds: Context to keep after transcription (0.5-5.0)
        stability_margin_seconds: Safety margin for Local Agreement (0.5-3.0)
        min_hypotheses_for_stability: Min hypotheses for stability (1-5)
    """

    # Model Configuration
    model_size: str = "base.en"
    device: str = "auto"
    compute_type: str = "int8"

    # VAD Configuration
    vad_threshold: float = 0.5
    min_speech_duration_ms: int = 250
    min_silence_duration_ms: int = 200
    speech_pad_ms: int = 30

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

    # Sliding Window / Local Agreement Configuration
    inference_mode: str = "vad_gated"  # "vad_gated" (default) or "sliding_window"
    inference_step_seconds: float = 2.0  # How often to trigger inference in sliding_window mode
    transcription_window_seconds: float = 8.0  # How much audio to transcribe per step
    min_window_seconds: float = 3.0  # Minimum window for initial output (progressive window)
    context_retention_seconds: float = 2.0  # Context kept after transcription
    stability_margin_seconds: float = 1.0  # Safety margin for Local Agreement
    min_hypotheses_for_stability: int = 2  # Min hypotheses required for stability

    def __post_init__(self) -> None:
        """Validate all configuration values are within acceptable ranges."""
        # Model validation
        if self.model_size not in VALID_MODEL_SIZES:
            raise ValueError(
                f"model_size must be one of {VALID_MODEL_SIZES}, got {self.model_size}"
            )
        if self.device not in VALID_DEVICES:
            raise ValueError(
                f"device must be one of {VALID_DEVICES}, got {self.device}"
            )
        if self.compute_type not in VALID_COMPUTE_TYPES:
            raise ValueError(
                f"compute_type must be one of {VALID_COMPUTE_TYPES}, got {self.compute_type}"
            )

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
        if not 0 <= self.speech_pad_ms <= 200:
            raise ValueError(
                f"speech_pad_ms must be in [0, 200], got {self.speech_pad_ms}"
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

        # Sliding Window / Local Agreement validation
        if self.inference_mode not in VALID_INFERENCE_MODES:
            raise ValueError(
                f"inference_mode must be one of {VALID_INFERENCE_MODES}, got {self.inference_mode}"
            )
        if not 0.5 <= self.inference_step_seconds <= 5.0:
            raise ValueError(
                f"inference_step_seconds must be in [0.5, 5.0], got {self.inference_step_seconds}"
            )
        if not 2.0 <= self.transcription_window_seconds <= 15.0:
            raise ValueError(
                f"transcription_window_seconds must be in [2.0, 15.0], got {self.transcription_window_seconds}"
            )
        if not 1.0 <= self.min_window_seconds <= 8.0:
            raise ValueError(
                f"min_window_seconds must be in [1.0, 8.0], got {self.min_window_seconds}"
            )
        if self.min_window_seconds > self.transcription_window_seconds:
            raise ValueError(
                f"min_window_seconds ({self.min_window_seconds}) cannot exceed "
                f"transcription_window_seconds ({self.transcription_window_seconds})"
            )
        if not 0.5 <= self.context_retention_seconds <= 5.0:
            raise ValueError(
                f"context_retention_seconds must be in [0.5, 5.0], got {self.context_retention_seconds}"
            )
        if not 0.5 <= self.stability_margin_seconds <= 3.0:
            raise ValueError(
                f"stability_margin_seconds must be in [0.5, 3.0], got {self.stability_margin_seconds}"
            )
        if not 1 <= self.min_hypotheses_for_stability <= 5:
            raise ValueError(
                f"min_hypotheses_for_stability must be in [1, 5], got {self.min_hypotheses_for_stability}"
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
            # Model configuration
            "model_size",
            "device",
            "compute_type",
            # VAD configuration
            "vad_threshold",
            "min_speech_duration_ms",
            "min_silence_duration_ms",
            "speech_pad_ms",
            # Timing configuration
            "min_silence_to_segment",
            "min_speech_duration",
            "max_segment_duration",
            # Interim configuration
            "inactivity_timeout",
            "interim_interval",
            "max_interim_duration",
            # Buffer configuration
            "max_buffer_seconds",
            # Diarization configuration
            "overlap_threshold",
            # Sliding Window / Local Agreement configuration
            "inference_mode",
            "inference_step_seconds",
            "transcription_window_seconds",
            "min_window_seconds",
            "context_retention_seconds",
            "stability_margin_seconds",
            "min_hypotheses_for_stability",
        }

        # Filter to only known keys
        filtered = {k: v for k, v in data.items() if k in valid_fields}

        return cls(**filtered)
