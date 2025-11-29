"""
Tests for telemetry type definitions.

TDD: Tests written before implementation.
"""

import pytest
from dataclasses import asdict


class TestStageMetrics:
    """Tests for StageMetrics dataclass."""

    def test_create_stage_metrics(self):
        """Can create StageMetrics with all fields."""
        from src.telemetry_types import StageMetrics

        metrics = StageMetrics(
            stage="asr",
            start_time=1000.0,
            duration_ms=150.5,
            audio_duration_ms=500.0,
            success=True,
            error=None,
        )
        assert metrics.stage == "asr"
        assert metrics.start_time == 1000.0
        assert metrics.duration_ms == 150.5
        assert metrics.audio_duration_ms == 500.0
        assert metrics.success is True
        assert metrics.error is None

    def test_stage_metrics_with_error(self):
        """StageMetrics can capture error message."""
        from src.telemetry_types import StageMetrics

        metrics = StageMetrics(
            stage="diarization",
            start_time=1000.0,
            duration_ms=50.0,
            audio_duration_ms=500.0,
            success=False,
            error="Model not loaded",
        )
        assert metrics.success is False
        assert metrics.error == "Model not loaded"

    def test_stage_metrics_rtf_calculation(self):
        """StageMetrics can calculate real-time factor."""
        from src.telemetry_types import StageMetrics

        metrics = StageMetrics(
            stage="asr",
            start_time=1000.0,
            duration_ms=100.0,  # 100ms to process
            audio_duration_ms=500.0,  # 500ms of audio
            success=True,
        )
        # RTF = processing_time / audio_duration = 100/500 = 0.2
        assert metrics.rtf == pytest.approx(0.2)

    def test_stage_metrics_rtf_zero_audio(self):
        """RTF returns 0.0 when audio_duration is zero."""
        from src.telemetry_types import StageMetrics

        metrics = StageMetrics(
            stage="vad",
            start_time=1000.0,
            duration_ms=10.0,
            audio_duration_ms=0.0,
            success=True,
        )
        assert metrics.rtf == 0.0

    def test_stage_metrics_to_dict(self):
        """StageMetrics serializes to dictionary."""
        from src.telemetry_types import StageMetrics

        metrics = StageMetrics(
            stage="alignment",
            start_time=1000.0,
            duration_ms=5.0,
            audio_duration_ms=500.0,
            success=True,
        )
        d = metrics.to_dict()
        assert d["stage"] == "alignment"
        assert d["duration_ms"] == 5.0
        assert "rtf" in d

    def test_stage_metrics_from_dict(self):
        """StageMetrics deserializes from dictionary."""
        from src.telemetry_types import StageMetrics

        data = {
            "stage": "vad",
            "start_time": 1000.0,
            "duration_ms": 10.0,
            "audio_duration_ms": 500.0,
            "success": True,
            "error": None,
        }
        metrics = StageMetrics.from_dict(data)
        assert metrics.stage == "vad"
        assert metrics.duration_ms == 10.0


class TestPipelineMetrics:
    """Tests for PipelineMetrics dataclass."""

    def test_create_pipeline_metrics(self):
        """Can create PipelineMetrics with all fields."""
        from src.telemetry_types import PipelineMetrics, StageMetrics

        stages = [
            StageMetrics("vad", 1000.0, 10.0, 500.0, True),
            StageMetrics("asr", 1010.0, 100.0, 500.0, True),
        ]
        metrics = PipelineMetrics(
            chunk_id=1,
            chunk_received_at=1000.0,
            processing_started_at=1000.5,
            processing_ended_at=1110.5,
            queue_wait_ms=0.5,
            total_processing_ms=110.0,
            end_to_end_ms=110.5,
            stages=stages,
            buffer_samples=8000,
            audio_samples_processed=8000,
        )
        assert metrics.chunk_id == 1
        assert metrics.queue_wait_ms == 0.5
        assert len(metrics.stages) == 2

    def test_pipeline_metrics_total_rtf(self):
        """PipelineMetrics calculates total RTF."""
        from src.telemetry_types import PipelineMetrics, StageMetrics

        metrics = PipelineMetrics(
            chunk_id=1,
            chunk_received_at=1000.0,
            processing_started_at=1000.0,
            processing_ended_at=1100.0,
            queue_wait_ms=0.0,
            total_processing_ms=100.0,  # 100ms to process
            end_to_end_ms=100.0,
            stages=[],
            buffer_samples=8000,
            audio_samples_processed=8000,  # 8000 samples @ 16kHz = 500ms
        )
        # RTF = 100ms / 500ms = 0.2
        assert metrics.rtf == pytest.approx(0.2)

    def test_pipeline_metrics_to_dict(self):
        """PipelineMetrics serializes to dictionary."""
        from src.telemetry_types import PipelineMetrics

        metrics = PipelineMetrics(
            chunk_id=1,
            chunk_received_at=1000.0,
            processing_started_at=1000.0,
            processing_ended_at=1100.0,
            queue_wait_ms=0.0,
            total_processing_ms=100.0,
            end_to_end_ms=100.0,
            stages=[],
            buffer_samples=8000,
            audio_samples_processed=8000,
        )
        d = metrics.to_dict()
        assert d["chunk_id"] == 1
        assert "stages" in d
        assert "rtf" in d

    def test_pipeline_metrics_from_dict(self):
        """PipelineMetrics deserializes from dictionary."""
        from src.telemetry_types import PipelineMetrics

        data = {
            "chunk_id": 5,
            "chunk_received_at": 1000.0,
            "processing_started_at": 1000.5,
            "processing_ended_at": 1100.5,
            "queue_wait_ms": 0.5,
            "total_processing_ms": 100.0,
            "end_to_end_ms": 100.5,
            "stages": [],
            "buffer_samples": 8000,
            "audio_samples_processed": 8000,
        }
        metrics = PipelineMetrics.from_dict(data)
        assert metrics.chunk_id == 5


class TestTelemetrySummary:
    """Tests for TelemetrySummary dataclass."""

    def test_create_telemetry_summary(self):
        """Can create TelemetrySummary with all fields."""
        from src.telemetry_types import TelemetrySummary

        summary = TelemetrySummary(
            window_seconds=30.0,
            chunks_processed=100,
            avg_queue_wait_ms=5.0,
            avg_processing_ms=150.0,
            avg_end_to_end_ms=155.0,
            real_time_factor=0.3,
            vad_avg_ms=10.0,
            asr_avg_ms=120.0,
            diarization_avg_ms=15.0,
            alignment_avg_ms=5.0,
            error_count=0,
            buffer_high_water_mark=16000,
        )
        assert summary.chunks_processed == 100
        assert summary.real_time_factor == 0.3

    def test_telemetry_summary_to_dict(self):
        """TelemetrySummary serializes to dictionary."""
        from src.telemetry_types import TelemetrySummary

        summary = TelemetrySummary(
            window_seconds=30.0,
            chunks_processed=50,
            avg_queue_wait_ms=10.0,
            avg_processing_ms=200.0,
            avg_end_to_end_ms=210.0,
            real_time_factor=0.4,
            vad_avg_ms=15.0,
            asr_avg_ms=150.0,
            diarization_avg_ms=25.0,
            alignment_avg_ms=10.0,
            error_count=2,
            buffer_high_water_mark=24000,
        )
        d = summary.to_dict()
        assert d["chunks_processed"] == 50
        assert d["real_time_factor"] == 0.4
        assert d["error_count"] == 2

    def test_telemetry_summary_from_dict(self):
        """TelemetrySummary deserializes from dictionary."""
        from src.telemetry_types import TelemetrySummary

        data = {
            "window_seconds": 30.0,
            "chunks_processed": 75,
            "avg_queue_wait_ms": 8.0,
            "avg_processing_ms": 180.0,
            "avg_end_to_end_ms": 188.0,
            "real_time_factor": 0.36,
            "vad_avg_ms": 12.0,
            "asr_avg_ms": 140.0,
            "diarization_avg_ms": 20.0,
            "alignment_avg_ms": 8.0,
            "error_count": 1,
            "buffer_high_water_mark": 20000,
        }
        summary = TelemetrySummary.from_dict(data)
        assert summary.chunks_processed == 75
        assert summary.real_time_factor == 0.36

    def test_telemetry_summary_empty(self):
        """Can create empty summary for no-data case."""
        from src.telemetry_types import TelemetrySummary

        summary = TelemetrySummary.empty(window_seconds=30.0)
        assert summary.chunks_processed == 0
        assert summary.avg_processing_ms == 0.0
        assert summary.real_time_factor == 0.0
        assert summary.error_count == 0


class TestTelemetryConstants:
    """Tests for telemetry constants."""

    def test_sample_rate_constant(self):
        """SAMPLE_RATE constant is defined."""
        from src.telemetry_types import SAMPLE_RATE

        assert SAMPLE_RATE == 16000

    def test_stage_names(self):
        """STAGE_NAMES constant lists all stages."""
        from src.telemetry_types import STAGE_NAMES

        assert "vad" in STAGE_NAMES
        assert "asr" in STAGE_NAMES
        assert "diarization" in STAGE_NAMES
        assert "alignment" in STAGE_NAMES
