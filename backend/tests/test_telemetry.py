"""
Tests for TelemetryCollector class.

TDD: Tests written before implementation.
"""

import time
import threading
import pytest


class TestTelemetryCollector:
    """Tests for TelemetryCollector class."""

    def test_create_collector(self):
        """Can create TelemetryCollector with default window."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector()
        assert collector.window_seconds == 30.0

    def test_create_collector_custom_window(self):
        """Can create TelemetryCollector with custom window."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector(window_seconds=60.0)
        assert collector.window_seconds == 60.0

    def test_measure_stage_timing(self):
        """measure_stage records timing accurately."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector()

        with collector.measure_stage("asr", audio_samples=8000) as metrics:
            time.sleep(0.01)  # 10ms

        assert metrics.stage == "asr"
        assert metrics.duration_ms >= 10.0  # At least 10ms
        assert metrics.duration_ms < 50.0  # Reasonable upper bound
        assert metrics.audio_duration_ms == 500.0  # 8000 / 16000 * 1000
        assert metrics.success is True
        assert metrics.error is None

    def test_measure_stage_with_error(self):
        """measure_stage captures exceptions."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector()

        with pytest.raises(ValueError):
            with collector.measure_stage("asr", audio_samples=8000) as metrics:
                raise ValueError("Test error")

        assert metrics.success is False
        assert "Test error" in str(metrics.error)

    def test_record_chunk(self):
        """record_chunk stores metrics."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics

        collector = TelemetryCollector()

        metrics = PipelineMetrics(
            chunk_id=1,
            chunk_received_at=time.time(),
            processing_started_at=time.time(),
            processing_ended_at=time.time() + 0.1,
            queue_wait_ms=5.0,
            total_processing_ms=100.0,
            end_to_end_ms=105.0,
            stages=[],
            buffer_samples=8000,
            audio_samples_processed=8000,
        )
        collector.record_chunk(metrics)

        summary = collector.get_summary()
        assert summary.chunks_processed == 1

    def test_get_summary_empty(self):
        """get_summary returns empty summary when no data."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector()
        summary = collector.get_summary()

        assert summary.chunks_processed == 0
        assert summary.avg_processing_ms == 0.0
        assert summary.real_time_factor == 0.0

    def test_get_summary_averages(self):
        """get_summary calculates correct averages."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics, StageMetrics

        collector = TelemetryCollector()

        # Record 2 chunks with known values
        base_time = time.time()
        for i in range(2):
            stages = [
                StageMetrics("vad", base_time, 10.0, 500.0, True),
                StageMetrics("asr", base_time, 100.0, 500.0, True),
                StageMetrics("diarization", base_time, 20.0, 500.0, True),
                StageMetrics("alignment", base_time, 5.0, 500.0, True),
            ]
            metrics = PipelineMetrics(
                chunk_id=i,
                chunk_received_at=base_time,
                processing_started_at=base_time,
                processing_ended_at=base_time + 0.135,
                queue_wait_ms=10.0,
                total_processing_ms=135.0,
                end_to_end_ms=145.0,
                stages=stages,
                buffer_samples=8000,
                audio_samples_processed=8000,
            )
            collector.record_chunk(metrics)

        summary = collector.get_summary()
        assert summary.chunks_processed == 2
        assert summary.avg_queue_wait_ms == 10.0
        assert summary.avg_processing_ms == 135.0
        assert summary.avg_end_to_end_ms == 145.0
        assert summary.vad_avg_ms == 10.0
        assert summary.asr_avg_ms == 100.0
        assert summary.diarization_avg_ms == 20.0
        assert summary.alignment_avg_ms == 5.0

    def test_get_summary_rtf_calculation(self):
        """get_summary calculates RTF correctly."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics

        collector = TelemetryCollector()

        # 100ms to process 500ms of audio = RTF 0.2
        metrics = PipelineMetrics(
            chunk_id=1,
            chunk_received_at=time.time(),
            processing_started_at=time.time(),
            processing_ended_at=time.time() + 0.1,
            queue_wait_ms=0.0,
            total_processing_ms=100.0,
            end_to_end_ms=100.0,
            stages=[],
            buffer_samples=8000,
            audio_samples_processed=8000,
        )
        collector.record_chunk(metrics)

        summary = collector.get_summary()
        assert summary.real_time_factor == pytest.approx(0.2, rel=0.01)

    def test_get_summary_error_count(self):
        """get_summary counts errors correctly."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics, StageMetrics

        collector = TelemetryCollector()
        base_time = time.time()

        # One chunk with no errors
        collector.record_chunk(
            PipelineMetrics(
                chunk_id=1,
                chunk_received_at=base_time,
                processing_started_at=base_time,
                processing_ended_at=base_time + 0.1,
                queue_wait_ms=0.0,
                total_processing_ms=100.0,
                end_to_end_ms=100.0,
                stages=[StageMetrics("asr", base_time, 100.0, 500.0, True)],
                buffer_samples=8000,
                audio_samples_processed=8000,
            )
        )

        # One chunk with error
        collector.record_chunk(
            PipelineMetrics(
                chunk_id=2,
                chunk_received_at=base_time,
                processing_started_at=base_time,
                processing_ended_at=base_time + 0.1,
                queue_wait_ms=0.0,
                total_processing_ms=50.0,
                end_to_end_ms=50.0,
                stages=[StageMetrics("asr", base_time, 50.0, 500.0, False, "Error")],
                buffer_samples=8000,
                audio_samples_processed=8000,
            )
        )

        summary = collector.get_summary()
        assert summary.error_count == 1

    def test_get_summary_buffer_high_water_mark(self):
        """get_summary tracks max buffer size."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics

        collector = TelemetryCollector()
        base_time = time.time()

        # Record chunks with different buffer sizes
        for buffer_size in [8000, 16000, 12000]:
            collector.record_chunk(
                PipelineMetrics(
                    chunk_id=1,
                    chunk_received_at=base_time,
                    processing_started_at=base_time,
                    processing_ended_at=base_time + 0.1,
                    queue_wait_ms=0.0,
                    total_processing_ms=100.0,
                    end_to_end_ms=100.0,
                    stages=[],
                    buffer_samples=buffer_size,
                    audio_samples_processed=8000,
                )
            )

        summary = collector.get_summary()
        assert summary.buffer_high_water_mark == 16000

    def test_reset_clears_data(self):
        """reset clears all collected data."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics

        collector = TelemetryCollector()

        # Add some data
        collector.record_chunk(
            PipelineMetrics(
                chunk_id=1,
                chunk_received_at=time.time(),
                processing_started_at=time.time(),
                processing_ended_at=time.time() + 0.1,
                queue_wait_ms=5.0,
                total_processing_ms=100.0,
                end_to_end_ms=105.0,
                stages=[],
                buffer_samples=8000,
                audio_samples_processed=8000,
            )
        )

        assert collector.get_summary().chunks_processed == 1

        collector.reset()

        assert collector.get_summary().chunks_processed == 0

    def test_thread_safety(self):
        """Collector is thread-safe under concurrent access."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics

        collector = TelemetryCollector()
        errors = []

        def record_chunks():
            try:
                base_time = time.time()
                for i in range(100):
                    collector.record_chunk(
                        PipelineMetrics(
                            chunk_id=i,
                            chunk_received_at=base_time,
                            processing_started_at=base_time,
                            processing_ended_at=base_time + 0.001,
                            queue_wait_ms=1.0,
                            total_processing_ms=10.0,
                            end_to_end_ms=11.0,
                            stages=[],
                            buffer_samples=8000,
                            audio_samples_processed=8000,
                        )
                    )
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=record_chunks) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        # Should have recorded 500 chunks (5 threads * 100 chunks)
        assert collector.get_summary().chunks_processed == 500

    def test_get_recent_chunks(self):
        """Can get recent chunk metrics."""
        from src.telemetry import TelemetryCollector
        from src.telemetry_types import PipelineMetrics

        collector = TelemetryCollector()
        base_time = time.time()

        # Record 5 chunks
        for i in range(5):
            collector.record_chunk(
                PipelineMetrics(
                    chunk_id=i,
                    chunk_received_at=base_time,
                    processing_started_at=base_time,
                    processing_ended_at=base_time + 0.1,
                    queue_wait_ms=0.0,
                    total_processing_ms=100.0,
                    end_to_end_ms=100.0,
                    stages=[],
                    buffer_samples=8000,
                    audio_samples_processed=8000,
                )
            )

        # Get last 3 chunks
        recent = collector.get_recent_chunks(3)
        assert len(recent) == 3
        assert recent[0].chunk_id == 2  # Oldest of last 3
        assert recent[2].chunk_id == 4  # Most recent

    def test_start_chunk_returns_context(self):
        """start_chunk returns context for tracking."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector()
        context = collector.start_chunk(chunk_id=5, received_at=time.time())

        assert context.chunk_id == 5
        assert context.received_at is not None

    def test_finish_chunk_records_metrics(self):
        """finish_chunk completes and records metrics."""
        from src.telemetry import TelemetryCollector

        collector = TelemetryCollector()

        # Start a chunk
        context = collector.start_chunk(chunk_id=1, received_at=time.time())

        # Record some stages
        with collector.measure_stage("vad", 8000) as vad_metrics:
            time.sleep(0.001)
        context.add_stage(vad_metrics)

        # Finish the chunk
        collector.finish_chunk(context, buffer_samples=8000)

        summary = collector.get_summary()
        assert summary.chunks_processed == 1
        assert summary.vad_avg_ms > 0
