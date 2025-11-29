"""
Telemetry type definitions for performance monitoring.

Provides type-safe dataclasses for tracking pipeline stage timings,
aggregate metrics, and rolling summaries.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Optional


# Audio sample rate used for RTF calculations
SAMPLE_RATE = 16000

# Valid stage names
STAGE_NAMES = ("vad", "asr", "diarization", "alignment")


@dataclass
class StageMetrics:
    """Timing metrics for a single pipeline stage.

    Attributes:
        stage: Stage name (vad, asr, diarization, alignment)
        start_time: Epoch timestamp when stage started
        duration_ms: Wall-clock time in milliseconds
        audio_duration_ms: Audio duration processed (for RTF calc)
        success: Whether stage completed successfully
        error: Error message if success=False
    """

    stage: str
    start_time: float
    duration_ms: float
    audio_duration_ms: float
    success: bool
    error: Optional[str] = None

    @property
    def rtf(self) -> float:
        """Calculate real-time factor for this stage.

        RTF < 1.0 means faster than real-time.

        Returns:
            Real-time factor (processing_time / audio_duration).
            Returns 0.0 if audio_duration is zero.
        """
        if self.audio_duration_ms <= 0:
            return 0.0
        return self.duration_ms / self.audio_duration_ms

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary with computed RTF."""
        d = asdict(self)
        d["rtf"] = self.rtf
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StageMetrics:
        """Deserialize from dictionary.

        Ignores extra fields like 'rtf' which is computed.
        """
        return cls(
            stage=data["stage"],
            start_time=data["start_time"],
            duration_ms=data["duration_ms"],
            audio_duration_ms=data["audio_duration_ms"],
            success=data["success"],
            error=data.get("error"),
        )


@dataclass
class PipelineMetrics:
    """Aggregate metrics for one pipeline invocation (chunk processing).

    Attributes:
        chunk_id: Sequence number of the audio chunk
        chunk_received_at: Epoch timestamp when chunk entered queue
        processing_started_at: Epoch timestamp when processing began
        processing_ended_at: Epoch timestamp when processing finished
        queue_wait_ms: Time chunk waited in queue
        total_processing_ms: Total processing time
        end_to_end_ms: Total time from chunk received to transcript emitted
        stages: Per-stage timing breakdown
        buffer_samples: Audio buffer size after processing
        audio_samples_processed: Number of samples processed this chunk
    """

    chunk_id: int
    chunk_received_at: float
    processing_started_at: float
    processing_ended_at: float
    queue_wait_ms: float
    total_processing_ms: float
    end_to_end_ms: float
    stages: list[StageMetrics] = field(default_factory=list)
    buffer_samples: int = 0
    audio_samples_processed: int = 0

    @property
    def rtf(self) -> float:
        """Calculate total real-time factor for this chunk.

        RTF < 1.0 means faster than real-time.

        Returns:
            Real-time factor (processing_time / audio_duration).
            Returns 0.0 if no audio was processed.
        """
        if self.audio_samples_processed <= 0:
            return 0.0
        audio_duration_ms = (self.audio_samples_processed / SAMPLE_RATE) * 1000
        return self.total_processing_ms / audio_duration_ms

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary with computed RTF."""
        d = asdict(self)
        d["stages"] = [s.to_dict() if isinstance(s, StageMetrics) else s for s in self.stages]
        d["rtf"] = self.rtf
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PipelineMetrics:
        """Deserialize from dictionary."""
        stages = [
            StageMetrics.from_dict(s) if isinstance(s, dict) else s
            for s in data.get("stages", [])
        ]
        return cls(
            chunk_id=data["chunk_id"],
            chunk_received_at=data["chunk_received_at"],
            processing_started_at=data["processing_started_at"],
            processing_ended_at=data["processing_ended_at"],
            queue_wait_ms=data["queue_wait_ms"],
            total_processing_ms=data["total_processing_ms"],
            end_to_end_ms=data["end_to_end_ms"],
            stages=stages,
            buffer_samples=data.get("buffer_samples", 0),
            audio_samples_processed=data.get("audio_samples_processed", 0),
        )


@dataclass
class TelemetrySummary:
    """Rolling summary of telemetry metrics.

    Provides aggregated statistics over a time window for UI display
    and performance monitoring.

    Attributes:
        window_seconds: Time window for rolling summary
        chunks_processed: Number of chunks in window
        avg_queue_wait_ms: Average queue wait time
        avg_processing_ms: Average total processing time
        avg_end_to_end_ms: Average end-to-end latency
        real_time_factor: Average RTF across all chunks
        vad_avg_ms: Average VAD stage time
        asr_avg_ms: Average ASR stage time
        diarization_avg_ms: Average diarization stage time
        alignment_avg_ms: Average alignment stage time
        error_count: Number of errors in window
        buffer_high_water_mark: Maximum buffer size seen
        model_size: Current Whisper model size (e.g., "base.en")
        device: Current compute device (cuda, cpu)
        compute_type: Current quantization type (int8, float16, float32)
    """

    window_seconds: float
    chunks_processed: int
    avg_queue_wait_ms: float
    avg_processing_ms: float
    avg_end_to_end_ms: float
    real_time_factor: float
    vad_avg_ms: float
    asr_avg_ms: float
    diarization_avg_ms: float
    alignment_avg_ms: float
    error_count: int
    buffer_high_water_mark: int
    # Model configuration (added for runtime visibility)
    model_size: str = "base.en"
    device: str = "cpu"
    compute_type: str = "int8"

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TelemetrySummary:
        """Deserialize from dictionary."""
        return cls(
            window_seconds=data["window_seconds"],
            chunks_processed=data["chunks_processed"],
            avg_queue_wait_ms=data["avg_queue_wait_ms"],
            avg_processing_ms=data["avg_processing_ms"],
            avg_end_to_end_ms=data["avg_end_to_end_ms"],
            real_time_factor=data["real_time_factor"],
            vad_avg_ms=data["vad_avg_ms"],
            asr_avg_ms=data["asr_avg_ms"],
            diarization_avg_ms=data["diarization_avg_ms"],
            alignment_avg_ms=data["alignment_avg_ms"],
            error_count=data["error_count"],
            buffer_high_water_mark=data["buffer_high_water_mark"],
            model_size=data.get("model_size", "base.en"),
            device=data.get("device", "cpu"),
            compute_type=data.get("compute_type", "int8"),
        )

    @classmethod
    def empty(
        cls,
        window_seconds: float = 30.0,
        model_size: str = "base.en",
        device: str = "cpu",
        compute_type: str = "int8",
    ) -> TelemetrySummary:
        """Create an empty summary for no-data case.

        Args:
            window_seconds: Time window to report
            model_size: Current model size
            device: Current device
            compute_type: Current compute type

        Returns:
            TelemetrySummary with all metrics at zero
        """
        return cls(
            window_seconds=window_seconds,
            chunks_processed=0,
            avg_queue_wait_ms=0.0,
            avg_processing_ms=0.0,
            avg_end_to_end_ms=0.0,
            real_time_factor=0.0,
            vad_avg_ms=0.0,
            asr_avg_ms=0.0,
            diarization_avg_ms=0.0,
            alignment_avg_ms=0.0,
            error_count=0,
            buffer_high_water_mark=0,
            model_size=model_size,
            device=device,
            compute_type=compute_type,
        )
