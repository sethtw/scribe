"""
Tests for streaming audio processing in pipeline.

Following TDD methodology: tests written before streaming implementation.
"""

import base64
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.pipeline import InferencePipeline
from src.types import AlignedSegment, TranscriptSegment


class TestStreamingAudioProcessing:
    """Tests for process_audio_stream method."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance with mocked models for testing."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)
            return pipeline

    def test_process_audio_stream_accepts_bytes(self, pipeline):
        """process_audio_stream accepts audio chunk as bytes."""
        # Create dummy audio chunk (16-bit PCM, 1 second at 16kHz)
        audio_samples = np.zeros(16000, dtype=np.int16)
        audio_bytes = audio_samples.tobytes()

        # Should not raise exception
        result = pipeline.process_audio_stream(audio_bytes)
        assert isinstance(result, list)

    def test_process_audio_stream_accepts_base64(self, pipeline):
        """process_audio_stream accepts base64-encoded audio."""
        audio_samples = np.zeros(16000, dtype=np.int16)
        audio_bytes = audio_samples.tobytes()
        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

        result = pipeline.process_audio_stream(audio_base64, encoding="base64")
        assert isinstance(result, list)

    def test_process_audio_stream_accumulates_chunks(self, pipeline):
        """Audio chunks accumulate in buffer before processing."""
        # Send multiple small chunks
        for i in range(5):
            audio_samples = np.zeros(3200, dtype=np.int16)  # 0.2s chunks
            audio_bytes = audio_samples.tobytes()
            pipeline.process_audio_stream(audio_bytes)

        # Buffer should contain accumulated audio
        assert pipeline.stream_buffer_size > 0

    def test_process_audio_stream_returns_segments_when_ready(self, pipeline):
        """Segments returned when speech ends (silence detected after speech)."""
        # Mock ASR to return transcript segments
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(
                text="The rogue rolls for stealth",
                start=0.0,
                end=2.5,
                confidence=0.95,
            )
        ])

        # Mock diarizer
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 2.5
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Step 1: Send speech audio (VAD returns False = speech detected)
        pipeline.vad.is_silence = MagicMock(return_value=False)
        speech_samples = np.zeros(80000, dtype=np.int16)  # 5 seconds speech
        pipeline.process_audio_stream(speech_samples.tobytes())

        # Step 2: Send silence audio to trigger transcription (VAD returns True)
        # Need multiple silence chunks to exceed min_silence_to_segment (0.7s)
        pipeline.vad.is_silence = MagicMock(return_value=True)
        for _ in range(3):  # 3 x 0.5s = 1.5s of silence
            silence_samples = np.zeros(8000, dtype=np.int16)  # 0.5 seconds
            result = pipeline.process_audio_stream(silence_samples.tobytes())
            if result:
                break

        # Should return transcript segments after silence ends speech
        assert len(result) > 0
        assert isinstance(result[0], AlignedSegment)

    def test_process_audio_stream_maintains_speaker_consistency(self, pipeline):
        """Speaker IDs remain consistent across chunks."""
        # Mock VAD to detect speech
        pipeline.vad.is_silence = MagicMock(return_value=False)

        # Mock diarizer to return speaker segments (method is 'process_chunk')
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 2.5
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Mock ASR (method is 'transcribe')
        pipeline.asr.transcribe = MagicMock(return_value=[
            TranscriptSegment(text="First chunk", start=0.0, end=2.5, confidence=0.95),
        ])

        # Send first chunk
        audio1 = np.zeros(40000, dtype=np.int16).tobytes()
        result1 = pipeline.process_audio_stream(audio1)

        # Send second chunk
        audio2 = np.zeros(40000, dtype=np.int16).tobytes()
        result2 = pipeline.process_audio_stream(audio2)

        # Both should have same speaker ID if same speaker
        if result1 and result2:
            assert result1[0].speaker_id == result2[0].speaker_id

    def test_process_audio_stream_handles_silence(self, pipeline):
        """Silence chunks don't produce spurious transcripts."""
        # Mock VAD to detect silence (is_silence returns True for silence)
        pipeline.vad.is_silence = MagicMock(return_value=True)

        audio_samples = np.zeros(80000, dtype=np.int16)  # Silent audio
        audio_bytes = audio_samples.tobytes()

        result = pipeline.process_audio_stream(audio_bytes)

        # Should return empty list (no speech detected)
        assert result == []

    def test_process_audio_stream_buffer_overflow_protection(self, pipeline):
        """Buffer doesn't grow indefinitely."""
        # Send many chunks without processing
        max_buffer_size = pipeline.max_buffer_seconds * 16000 * 2  # bytes

        for i in range(100):
            audio_samples = np.zeros(16000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            pipeline.process_audio_stream(audio_bytes)

        # Buffer should not exceed maximum
        assert pipeline.stream_buffer_size <= max_buffer_size


class TestStreamingRingBuffer:
    """Tests for ring buffer management."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)
            return pipeline

    def test_ring_buffer_initialization(self, pipeline):
        """Ring buffer initializes with correct size."""
        assert pipeline.stream_buffer_size == 0
        assert pipeline.max_buffer_seconds >= 5  # At least 5 seconds
        assert pipeline.stream_buffer is not None

    def test_ring_buffer_drops_oldest_when_full(self, pipeline):
        """Ring buffer drops oldest chunks when full."""
        # Fill buffer to capacity
        max_chunks = int(pipeline.max_buffer_seconds * 16000 / 3200) + 10

        for i in range(max_chunks):
            audio_samples = np.zeros(3200, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            pipeline.process_audio_stream(audio_bytes)

        # Buffer should be at or near max size, not larger
        assert pipeline.stream_buffer_size <= pipeline.max_buffer_seconds * 16000 * 2

    def test_ring_buffer_clears_on_reset(self, pipeline):
        """Ring buffer clears when pipeline resets."""
        # Add some audio
        audio_samples = np.zeros(16000, dtype=np.int16)
        audio_bytes = audio_samples.tobytes()
        pipeline.process_audio_stream(audio_bytes)

        # Reset pipeline
        pipeline.reset()

        # Buffer should be empty
        assert pipeline.stream_buffer_size == 0


class TestStreamingProcessingFlow:
    """Tests for complete streaming processing flow."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance with mocked models."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)

            # Mock VAD to detect speech
            pipeline.vad.is_silence = MagicMock(return_value=False)

            # Mock ASR (method is 'transcribe')
            pipeline.asr.transcribe = MagicMock(return_value=[
                TranscriptSegment(text="Test", start=0.0, end=1.0, confidence=0.95),
            ])

            # Mock diarizer - create proper mock with speaker_id attribute
            mock_speaker_segment = MagicMock()
            mock_speaker_segment.speaker_id = "speaker_0"
            mock_speaker_segment.start = 0.0
            mock_speaker_segment.end = 1.0

            # Method is 'process_chunk'
            pipeline.diarizer.process_chunk = MagicMock(return_value=[
                mock_speaker_segment,
            ])

            return pipeline

    def test_streaming_flow_end_to_end(self, pipeline):
        """Complete flow: bytes → buffer → VAD → ASR → diarization → alignment."""
        # Send audio chunk
        audio_samples = np.zeros(80000, dtype=np.int16)  # 5 seconds
        audio_bytes = audio_samples.tobytes()

        result = pipeline.process_audio_stream(audio_bytes)

        # Should return aligned segments
        assert isinstance(result, list)
        if result:  # If processing triggered
            assert isinstance(result[0], AlignedSegment)
            assert result[0].text == "Test"
            assert result[0].speaker_id == "speaker_0"

    def test_streaming_processes_incrementally(self, pipeline):
        """Streaming processes audio incrementally, not all at once."""
        # Send multiple chunks
        results = []
        for i in range(3):
            audio_samples = np.zeros(80000, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()
            result = pipeline.process_audio_stream(audio_bytes)
            results.append(result)

        # At least some chunks should produce results
        assert any(len(r) > 0 for r in results)

    def test_streaming_handles_choppy_audio(self, pipeline):
        """Streaming handles irregular chunk sizes (simulates packet loss)."""
        chunk_sizes = [16000, 8000, 32000, 4000, 16000]  # Variable sizes

        for size in chunk_sizes:
            audio_samples = np.zeros(size, dtype=np.int16)
            audio_bytes = audio_samples.tobytes()

            # Should not crash
            result = pipeline.process_audio_stream(audio_bytes)
            assert isinstance(result, list)


class TestStreamingTimestamps:
    """Tests for timestamp tracking in streaming mode."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance."""
        with patch("src.pipeline.SileroVAD"), \
             patch("src.pipeline.WhisperASR"), \
             patch("src.pipeline.StreamingDiarizer"):
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)
            return pipeline

    def test_streaming_timestamps_monotonic(self, pipeline):
        """Segment timestamps increase monotonically."""
        # Mock VAD to detect speech
        pipeline.vad.is_silence = MagicMock(return_value=False)

        # Mock diarizer
        mock_speaker_segment = MagicMock()
        mock_speaker_segment.speaker_id = "speaker_0"
        mock_speaker_segment.start = 0.0
        mock_speaker_segment.end = 2.0
        pipeline.diarizer.process_chunk = MagicMock(return_value=[mock_speaker_segment])

        # Mock ASR (method is 'transcribe')
        pipeline.asr.transcribe = MagicMock(side_effect=[
            [TranscriptSegment(text="First", start=0.0, end=1.0, confidence=0.95)],
            [TranscriptSegment(text="Second", start=1.0, end=2.0, confidence=0.95)],
        ])

        # Send two chunks
        audio_samples = np.zeros(80000, dtype=np.int16)
        audio_bytes = audio_samples.tobytes()

        result1 = pipeline.process_audio_stream(audio_bytes)
        result2 = pipeline.process_audio_stream(audio_bytes)

        # Timestamps should not overlap or go backwards
        if result1 and result2:
            assert result2[0].start >= result1[0].end

    def test_streaming_tracks_session_time(self, pipeline):
        """Pipeline tracks total session time."""
        # Send audio chunks
        for i in range(3):
            audio_samples = np.zeros(16000, dtype=np.int16)  # 1 second each
            audio_bytes = audio_samples.tobytes()
            pipeline.process_audio_stream(audio_bytes)

        # Session time should reflect accumulated audio
        assert pipeline.session_time_seconds >= 3.0
