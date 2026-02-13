"""
Batch transcription types and configuration.

This module provides frozen dataclasses for batch audio transcription jobs.
Batch processing uses the pipeline in batch_30s mode for optimal quality.
"""

from dataclasses import dataclass, field
from typing import List, Literal, Optional
from datetime import datetime
from src.types import AlignedSegment


@dataclass(frozen=True)
class BatchConfig:
    """Configuration for batch transcription - optimized for quality.

    Uses conservative defaults for highest quality output:
    - large-v2 model for best accuracy
    - VAD enabled to filter silence
    - Diarization enabled for speaker identification
    - Segment merging for cleaner output
    """

    model_size: str = "large-v2"
    device: str = "auto"
    compute_type: str = "int8"
    enable_vad: bool = True
    enable_diarization: bool = True
    merge_segments: bool = True
    initial_prompt: str = ""
    language: str = "en"

    def __post_init__(self):
        """Validate configuration on initialization."""
        valid_models = [
            "tiny", "base", "small", "medium", "large-v2",
            "tiny.en", "base.en", "small.en", "medium.en"
        ]
        if self.model_size not in valid_models:
            raise ValueError(
                f"Invalid model: {self.model_size}. "
                f"Valid models: {', '.join(valid_models)}"
            )

        valid_devices = ["auto", "cpu", "cuda"]
        if self.device not in valid_devices:
            raise ValueError(
                f"Invalid device: {self.device}. "
                f"Valid devices: {', '.join(valid_devices)}"
            )

        valid_compute_types = ["int8", "float16", "float32"]
        if self.compute_type not in valid_compute_types:
            raise ValueError(
                f"Invalid compute_type: {self.compute_type}. "
                f"Valid types: {', '.join(valid_compute_types)}"
            )

        # Whisper supported languages (ISO 639-1 codes)
        valid_languages = {
            "af", "am", "ar", "as", "az", "ba", "be", "bg", "bn", "bo",
            "br", "bs", "ca", "cs", "cy", "da", "de", "el", "en", "es",
            "et", "eu", "fa", "fi", "fo", "fr", "gl", "gu", "ha", "haw",
            "he", "hi", "hr", "ht", "hu", "hy", "id", "is", "it", "ja",
            "jw", "ka", "kk", "km", "kn", "ko", "la", "lb", "ln", "lo",
            "lt", "lv", "mg", "mi", "mk", "ml", "mn", "mr", "ms", "mt",
            "my", "ne", "nl", "nn", "no", "oc", "pa", "pl", "ps", "pt",
            "ro", "ru", "sa", "sd", "si", "sk", "sl", "sn", "so", "sq",
            "sr", "su", "sv", "sw", "ta", "te", "tg", "th", "tk", "tl",
            "tr", "tt", "uk", "ur", "uz", "vi", "yi", "yo", "zh", "yue",
        }
        if self.language not in valid_languages:
            raise ValueError(
                f"Invalid language: {self.language}. "
                f"Must be an ISO 639-1 language code supported by Whisper."
            )

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "model_size": self.model_size,
            "device": self.device,
            "compute_type": self.compute_type,
            "enable_vad": self.enable_vad,
            "enable_diarization": self.enable_diarization,
            "merge_segments": self.merge_segments,
            "initial_prompt": self.initial_prompt,
            "language": self.language,
        }


@dataclass(frozen=True)
class BatchJob:
    """Represents a batch transcription job with state tracking.

    Jobs progress through states: queued → processing → completed/failed
    Metrics (RTF, duration) are populated upon completion.
    """

    job_id: str
    filename: str
    status: Literal[
        "queued", "loading_audio", "loading_model",
        "transcribing", "processing", "completed", "failed"
    ]
    config: BatchConfig
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result: Optional[List[AlignedSegment]] = None
    audio_duration_seconds: Optional[float] = None
    processing_time_seconds: Optional[float] = None
    rtf: Optional[float] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization.

        Returns:
            Dictionary representation suitable for API responses.
        """
        return {
            "job_id": self.job_id,
            "filename": self.filename,
            "status": self.status,
            "config": self.config.to_dict(),
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error_message": self.error_message,
            "result": [seg.to_dict() for seg in self.result] if self.result else None,
            "audio_duration_seconds": self.audio_duration_seconds,
            "processing_time_seconds": self.processing_time_seconds,
            "rtf": self.rtf,
        }

    def with_status(
        self,
        status: Literal[
        "queued", "loading_audio", "loading_model",
        "transcribing", "processing", "completed", "failed"
    ],
        **kwargs
    ) -> "BatchJob":
        """Create new job with updated status and optional fields.

        Args:
            status: New job status
            **kwargs: Additional fields to update (started_at, completed_at, etc.)

        Returns:
            New BatchJob instance with updated fields.
        """
        current_dict = {
            "job_id": self.job_id,
            "filename": self.filename,
            "status": status,
            "config": self.config,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "error_message": self.error_message,
            "result": self.result,
            "audio_duration_seconds": self.audio_duration_seconds,
            "processing_time_seconds": self.processing_time_seconds,
            "rtf": self.rtf,
        }
        current_dict.update(kwargs)
        return BatchJob(**current_dict)
