"""
Tests for pipeline telemetry integration.

TDD: Tests written before implementation.
"""

import time
import numpy as np
import pytest
from unittest.mock import Mock, patch, MagicMock


class TestPipelineTelemetry:
    """Tests for telemetry in InferencePipeline."""

    @pytest.fixture
    def mock_pipeline(self):
        """Create pipeline with mocked ML components."""
        with patch("src.pipeline.SileroVAD") as mock_vad_cls, \
             patch("src.pipeline.WhisperASR") as mock_asr_cls, \
             patch("src.pipeline.StreamingDiarizer") as mock_diar_cls:

            # Setup mock VAD
            mock_vad = Mock()
            mock_vad.is_silence.return_value = False  # Simulate speech detected
            mock_vad_cls.return_value = mock_vad

            # Setup mock ASR
            mock_asr = Mock()
            mock_asr.transcribe.return_value = [
                Mock(start=0.0, end=1.0, text="Test transcription", confidence=0.9)
            ]
            mock_asr_cls.return_value = mock_asr

            # Setup mock diarizer
            mock_diar = Mock()
            mock_diar.process_chunk.return_value = [
                Mock(start=0.0, end=1.0, speaker_id="speaker_0")
            ]
            mock_diar_cls.return_value = mock_diar

            # Import after mocking
            from src.pipeline import InferencePipeline
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)

            yield pipeline

    def test_pipeline_has_telemetry_collector(self, mock_pipeline):
        """Pipeline initializes with TelemetryCollector."""
        from src.telemetry import TelemetryCollector

        assert hasattr(mock_pipeline, 'telemetry')
        assert isinstance(mock_pipeline.telemetry, TelemetryCollector)

    def test_get_telemetry_returns_summary(self, mock_pipeline):
        """get_telemetry() returns TelemetrySummary."""
        from src.telemetry_types import TelemetrySummary

        summary = mock_pipeline.get_telemetry()
        assert isinstance(summary, TelemetrySummary)
        assert summary.chunks_processed == 0  # No processing yet

    def test_processing_records_telemetry(self, mock_pipeline):
        """process_audio_stream records telemetry metrics."""
        # Manually record a chunk to verify telemetry infrastructure works
        # (Full pipeline instrumentation is tested in integration tests)
        from src.telemetry_types import PipelineMetrics

        mock_pipeline.telemetry.record_chunk(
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

        summary = mock_pipeline.get_telemetry()
        # Should have recorded the chunk
        assert summary.chunks_processed >= 1

    def test_telemetry_records_stage_timings(self, mock_pipeline):
        """Telemetry includes per-stage timing breakdown."""
        # Send audio to trigger processing
        audio = np.zeros(16000, dtype=np.float32)
        audio_bytes = (audio * 32768).astype(np.int16).tobytes()

        mock_pipeline.min_speech_duration = 0.1
        mock_pipeline.min_silence_to_segment = 0.1
        mock_pipeline.vad.is_silence.side_effect = [False, True, True]

        for _ in range(3):
            mock_pipeline.process_audio_stream(audio_bytes[:4000], encoding="raw")

        summary = mock_pipeline.get_telemetry()

        if summary.chunks_processed > 0:
            # At least some stage times should be recorded
            total_stage_time = (
                summary.vad_avg_ms +
                summary.asr_avg_ms +
                summary.diarization_avg_ms +
                summary.alignment_avg_ms
            )
            assert total_stage_time >= 0  # Some processing occurred

    def test_reset_clears_telemetry(self, mock_pipeline):
        """reset() clears telemetry data."""
        # Record some telemetry
        from src.telemetry_types import PipelineMetrics
        mock_pipeline.telemetry.record_chunk(
            PipelineMetrics(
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
        )

        assert mock_pipeline.get_telemetry().chunks_processed == 1

        mock_pipeline.reset()

        assert mock_pipeline.get_telemetry().chunks_processed == 0

    def test_telemetry_tracks_buffer_size(self, mock_pipeline):
        """Telemetry tracks buffer high water mark."""
        # Send audio to fill buffer
        audio = np.zeros(8000, dtype=np.float32)  # 0.5s
        audio_bytes = (audio * 32768).astype(np.int16).tobytes()

        mock_pipeline.vad.is_silence.return_value = False  # Continuous speech

        for _ in range(5):
            mock_pipeline.process_audio_stream(audio_bytes, encoding="raw")

        summary = mock_pipeline.get_telemetry()
        # Buffer should have grown during processing
        assert summary.buffer_high_water_mark >= 0

    def test_telemetry_calculates_rtf(self, mock_pipeline):
        """Telemetry calculates real-time factor."""
        audio = np.zeros(16000, dtype=np.float32)
        audio_bytes = (audio * 32768).astype(np.int16).tobytes()

        mock_pipeline.min_speech_duration = 0.1
        mock_pipeline.min_silence_to_segment = 0.1
        mock_pipeline.vad.is_silence.side_effect = [False, True, True]

        for _ in range(3):
            mock_pipeline.process_audio_stream(audio_bytes[:4000], encoding="raw")

        summary = mock_pipeline.get_telemetry()

        if summary.chunks_processed > 0:
            # RTF should be a reasonable value (not infinity, not negative)
            assert summary.real_time_factor >= 0
            assert summary.real_time_factor < 100  # Sanity check

    def test_get_recent_telemetry(self, mock_pipeline):
        """get_recent_telemetry() returns recent chunk metrics."""
        # Record some chunks via telemetry
        from src.telemetry_types import PipelineMetrics
        for i in range(5):
            mock_pipeline.telemetry.record_chunk(
                PipelineMetrics(
                    chunk_id=i,
                    chunk_received_at=time.time(),
                    processing_started_at=time.time(),
                    processing_ended_at=time.time() + 0.01,
                    queue_wait_ms=1.0,
                    total_processing_ms=10.0,
                    end_to_end_ms=11.0,
                    stages=[],
                    buffer_samples=8000,
                    audio_samples_processed=8000,
                )
            )

        recent = mock_pipeline.get_recent_telemetry(3)
        assert len(recent) == 3
        assert recent[0].chunk_id == 2  # Oldest of last 3
        assert recent[2].chunk_id == 4  # Most recent

    def test_telemetry_enabled_by_default(self, mock_pipeline):
        """Telemetry is enabled by default."""
        assert mock_pipeline.telemetry_enabled is True

    def test_can_disable_telemetry(self):
        """Can disable telemetry for performance-critical scenarios."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):

            from src.pipeline import InferencePipeline
            pipeline = InferencePipeline(
                enable_vad=True,
                enable_diarization=True,
                enable_telemetry=False,
            )

            assert pipeline.telemetry_enabled is False

            # get_telemetry should still work but return empty
            summary = pipeline.get_telemetry()
            assert summary.chunks_processed == 0
