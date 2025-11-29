"""
Telemetry collector for performance monitoring.

Provides lightweight instrumentation for pipeline stages with
thread-safe collection and rolling window aggregation.
"""

from __future__ import annotations

import time
import threading
from collections import deque
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Generator, Optional

from src.telemetry_types import (
    StageMetrics,
    PipelineMetrics,
    TelemetrySummary,
    SAMPLE_RATE,
    STAGE_NAMES,
)


@dataclass
class ChunkContext:
    """Context for tracking a chunk through the pipeline.

    Created by start_chunk(), passed through stages, completed by finish_chunk().
    """

    chunk_id: int
    received_at: float
    started_at: float = field(default_factory=time.perf_counter)
    stages: list[StageMetrics] = field(default_factory=list)
    audio_samples: int = 0

    def add_stage(self, metrics: StageMetrics) -> None:
        """Add stage metrics to this chunk."""
        self.stages.append(metrics)
        # Update audio samples from any stage that reports it
        if metrics.audio_duration_ms > 0:
            self.audio_samples = int(metrics.audio_duration_ms / 1000 * SAMPLE_RATE)


class TelemetryCollector:
    """Collects and aggregates pipeline performance metrics.

    Thread-safe collection with rolling window for summary statistics.
    Designed for minimal overhead (<1ms per chunk).

    Usage:
        collector = TelemetryCollector()

        # Start tracking a chunk
        context = collector.start_chunk(chunk_id=1, received_at=time.time())

        # Measure each stage
        with collector.measure_stage("vad", 8000) as metrics:
            # ... do VAD ...
        context.add_stage(metrics)

        # Finish the chunk
        collector.finish_chunk(context, buffer_samples=8000)

        # Get summary for UI
        summary = collector.get_summary()
    """

    def __init__(self, window_seconds: float = 30.0, max_chunks: int = 1000):
        """Initialize collector.

        Args:
            window_seconds: Time window for rolling statistics
            max_chunks: Maximum chunks to retain (prevents memory growth)
        """
        self.window_seconds = window_seconds
        self._max_chunks = max_chunks
        self._chunks: deque[PipelineMetrics] = deque(maxlen=max_chunks)
        self._lock = threading.Lock()

    @contextmanager
    def measure_stage(
        self, stage: str, audio_samples: int
    ) -> Generator[StageMetrics, None, None]:
        """Context manager for timing a pipeline stage.

        Args:
            stage: Stage name (vad, asr, diarization, alignment)
            audio_samples: Number of audio samples being processed

        Yields:
            StageMetrics object that will be populated after context exits

        Raises:
            Any exception raised within the context (after recording it)
        """
        audio_duration_ms = (audio_samples / SAMPLE_RATE) * 1000
        start_time = time.time()
        start_perf = time.perf_counter()

        metrics = StageMetrics(
            stage=stage,
            start_time=start_time,
            duration_ms=0.0,
            audio_duration_ms=audio_duration_ms,
            success=True,
            error=None,
        )

        try:
            yield metrics
        except Exception as e:
            metrics.success = False
            metrics.error = str(e)
            raise
        finally:
            end_perf = time.perf_counter()
            metrics.duration_ms = (end_perf - start_perf) * 1000

    def record_chunk(self, metrics: PipelineMetrics) -> None:
        """Record metrics for a completed chunk.

        Args:
            metrics: Complete metrics for the chunk
        """
        with self._lock:
            self._chunks.append(metrics)

    def start_chunk(self, chunk_id: int, received_at: float) -> ChunkContext:
        """Start tracking a new chunk.

        Args:
            chunk_id: Sequence number of the chunk
            received_at: Epoch timestamp when chunk was received

        Returns:
            ChunkContext for tracking stages
        """
        return ChunkContext(
            chunk_id=chunk_id,
            received_at=received_at,
            started_at=time.perf_counter(),
        )

    def finish_chunk(
        self,
        context: ChunkContext,
        buffer_samples: int = 0,
    ) -> PipelineMetrics:
        """Complete chunk tracking and record metrics.

        Args:
            context: ChunkContext from start_chunk()
            buffer_samples: Current buffer size after processing

        Returns:
            Completed PipelineMetrics
        """
        end_perf = time.perf_counter()
        end_time = time.time()

        processing_ms = (end_perf - context.started_at) * 1000
        queue_wait_ms = (context.started_at - context.received_at) * 1000 if context.received_at else 0

        # Calculate end-to-end using perf_counter for accuracy
        # received_at is epoch time, so use time.time() for end
        end_to_end_ms = (end_time - context.received_at) * 1000 if context.received_at else processing_ms

        metrics = PipelineMetrics(
            chunk_id=context.chunk_id,
            chunk_received_at=context.received_at,
            processing_started_at=context.received_at + (context.started_at - context.received_at) if context.received_at else context.started_at,
            processing_ended_at=end_time,
            queue_wait_ms=max(0, queue_wait_ms),  # Clamp to 0 if negative
            total_processing_ms=processing_ms,
            end_to_end_ms=max(0, end_to_end_ms),
            stages=context.stages,
            buffer_samples=buffer_samples,
            audio_samples_processed=context.audio_samples,
        )

        self.record_chunk(metrics)
        return metrics

    def get_summary(self) -> TelemetrySummary:
        """Get rolling summary of recent metrics.

        Returns:
            TelemetrySummary with aggregated statistics
        """
        with self._lock:
            if not self._chunks:
                return TelemetrySummary.empty(self.window_seconds)

            # Filter to window
            now = time.time()
            cutoff = now - self.window_seconds
            recent = [c for c in self._chunks if c.chunk_received_at >= cutoff]

            if not recent:
                return TelemetrySummary.empty(self.window_seconds)

            n = len(recent)

            # Calculate averages
            avg_queue_wait = sum(c.queue_wait_ms for c in recent) / n
            avg_processing = sum(c.total_processing_ms for c in recent) / n
            avg_end_to_end = sum(c.end_to_end_ms for c in recent) / n

            # Calculate RTF
            total_processing_ms = sum(c.total_processing_ms for c in recent)
            total_audio_samples = sum(c.audio_samples_processed for c in recent)
            if total_audio_samples > 0:
                total_audio_ms = (total_audio_samples / SAMPLE_RATE) * 1000
                rtf = total_processing_ms / total_audio_ms
            else:
                rtf = 0.0

            # Calculate per-stage averages
            stage_totals: dict[str, tuple[float, int]] = {
                name: (0.0, 0) for name in STAGE_NAMES
            }
            for chunk in recent:
                for stage in chunk.stages:
                    if stage.stage in stage_totals:
                        total, count = stage_totals[stage.stage]
                        stage_totals[stage.stage] = (total + stage.duration_ms, count + 1)

            stage_avgs = {
                name: (total / count if count > 0 else 0.0)
                for name, (total, count) in stage_totals.items()
            }

            # Count errors
            error_count = sum(
                1 for chunk in recent for stage in chunk.stages if not stage.success
            )

            # Track high water mark
            buffer_hwm = max(c.buffer_samples for c in recent) if recent else 0

            return TelemetrySummary(
                window_seconds=self.window_seconds,
                chunks_processed=n,
                avg_queue_wait_ms=avg_queue_wait,
                avg_processing_ms=avg_processing,
                avg_end_to_end_ms=avg_end_to_end,
                real_time_factor=rtf,
                vad_avg_ms=stage_avgs.get("vad", 0.0),
                asr_avg_ms=stage_avgs.get("asr", 0.0),
                diarization_avg_ms=stage_avgs.get("diarization", 0.0),
                alignment_avg_ms=stage_avgs.get("alignment", 0.0),
                error_count=error_count,
                buffer_high_water_mark=buffer_hwm,
            )

    def get_recent_chunks(self, n: int = 10) -> list[PipelineMetrics]:
        """Get most recent chunk metrics.

        Args:
            n: Number of chunks to return

        Returns:
            List of most recent PipelineMetrics (oldest first)
        """
        with self._lock:
            if not self._chunks:
                return []
            # Return last n items, oldest first
            recent = list(self._chunks)[-n:]
            return recent

    def reset(self) -> None:
        """Clear all collected metrics."""
        with self._lock:
            self._chunks.clear()
