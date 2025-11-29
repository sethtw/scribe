"""
Tests for batch 30s inference mode in pipeline.

Following TDD methodology: tests for batch mode quality baseline.
"""

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.pipeline import InferencePipeline
from src.types import AlignedSegment, TranscriptSegment


class TestBatch30sMode:
    """Tests for batch_30s inference mode."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance with batch_30s mode."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)
            # Set to batch_30s mode
            pipeline.inference_mode = "batch_30s"
            return pipeline

    def test_batch_mode_waits_for_30_seconds(self, pipeline):
        """Batch mode accumulates 30s before transcription."""
        # Mock ASR
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(text="Test", start=0.0, end=1.0, confidence=0.95),
        ])

        # Send 25 seconds of audio (not enough for 30s batch)
        for i in range(25):
            audio_samples = np.zeros(16000, dtype=np.int16)  # 1 second each
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)
            # Should not transcribe yet
            assert result == []

        # Send 5 more seconds to reach 30s
        for i in range(5):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)

        # Should transcribe after 30s
        # ASR should have been called
        assert pipeline.asr.transcribe.called

    def test_batch_mode_returns_stable_segments(self, pipeline):
        """All segments from batch mode are marked stable/final."""
        # Mock ASR
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(text="First segment", start=0.0, end=5.0, confidence=0.95),
            TranscriptSegment(text="Second segment", start=5.0, end=10.0, confidence=0.90),
        ])

        # Mock diarizer
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 10.0
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Send 30 seconds
        for i in range(30):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)

        # Last result should have segments
        assert len(result) > 0
        # All should be stable and final
        for seg in result:
            assert seg.is_final is True
            assert seg.stability == "stable"

    def test_batch_mode_timeout_flushes_partial(self, pipeline):
        """Batch mode flushes partial buffer after timeout."""
        # Mock ASR
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(text="Test", start=0.0, end=1.0, confidence=0.95),
        ])

        # Mock diarizer
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 1.0
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Send only 10 seconds
        for i in range(10):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)

        # Should not transcribe yet
        assert not pipeline.asr.transcribe.called

        # Fast-forward time past timeout (35s)
        pipeline.session_time_seconds = 36.0

        # Send one more chunk to trigger timeout check
        audio_samples = np.zeros(16000, dtype=np.int16)
        audio_bytes = audio_samples.tobytes()
        result = pipeline.process_audio_stream(audio_bytes)

        # Should have flushed partial buffer
        assert pipeline.asr.transcribe.called

    def test_batch_mode_no_interim_updates(self, pipeline):
        """Batch mode never sends interim updates."""
        # Mock ASR
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(text="Test", start=0.0, end=1.0, confidence=0.95),
        ])

        # Send 29 seconds (almost 30s)
        results = []
        for i in range(29):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)
            results.append(result)

        # All results should be empty (no interim updates)
        assert all(r == [] for r in results)

    def test_batch_mode_clears_buffer_after_transcription(self, pipeline):
        """Buffer is cleared after batch transcription."""
        # Mock ASR
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(text="Test", start=0.0, end=1.0, confidence=0.95),
        ])

        # Mock diarizer
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 1.0
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Send 30 seconds
        for i in range(30):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)

        # Buffer should be cleared (or minimal residual)
        assert len(pipeline.audio_buffer) == 0

    def test_batch_mode_continuous_batches(self, pipeline):
        """Multiple batches are processed continuously."""
        # Mock ASR
        call_count = 0

        def asr_side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            return [TranscriptSegment(text=f"Batch {call_count}", start=0.0, end=1.0, confidence=0.95)]

        pipeline.asr.transcribe = MagicMock(side_effect=asr_side_effect)

        # Mock diarizer
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 1.0
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Send 60 seconds (should create 2 batches)
        for i in range(60):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)

        # Should have transcribed 2 batches
        assert call_count == 2

    def test_batch_mode_reset_clears_state(self, pipeline):
        """Reset clears batch mode state."""
        # Send some audio
        for i in range(10):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            pipeline.process_audio_stream(audio_bytes)

        # Reset
        pipeline.reset()

        # State should be cleared
        assert len(pipeline.audio_buffer) == 0
        assert pipeline.last_batch_time == 0.0
        assert pipeline.session_time_seconds == 0.0


class TestBatch30sConfiguration:
    """Tests for batch_30s configuration."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):
            return InferencePipeline(enable_vad=True, enable_diarization=True)

    def test_can_switch_to_batch_mode(self, pipeline):
        """Pipeline can switch to batch_30s mode via configuration."""
        # Start in default mode
        assert pipeline.inference_mode == "vad_gated"

        # Switch to batch mode
        pipeline.configure({"inference_mode": "batch_30s"})

        # Should be in batch mode
        assert pipeline.inference_mode == "batch_30s"

    def test_batch_mode_validates_in_types(self, pipeline):
        """batch_30s is a valid inference mode."""
        from src.types import VALID_INFERENCE_MODES

        assert "batch_30s" in VALID_INFERENCE_MODES
