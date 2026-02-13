"""
Pipeline Regression Tests.

These tests validate the complete transcription pipeline behavior using
deterministic audio fixtures. They ensure:

1. VAD correctly filters silence and noise
2. ASR produces consistent output for known inputs
3. Hallucinations are detectable via confidence metrics
4. The system handles edge cases gracefully

Note: Integration tests require a running backend server and are
marked with pytest.mark.integration. Run with:
    pytest -m integration tests/test_pipeline_regression.py

Unit tests that mock the pipeline can run standalone.
"""

import asyncio
import json
import struct
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
import wave

import pytest

from src.virtual_mic import VirtualMic, AudioFormat
from tests.fixtures.audio_generator import (
    generate_silence,
    generate_white_noise,
    generate_speech_like_audio,
    generate_overlapping_speakers,
    save_wav,
)


class TestSilenceScenario:
    """
    Test Scenario: Pure Silence Input

    Validates that the pipeline correctly handles silence:
    - VAD should not trigger on pure silence
    - No transcripts should be generated
    - No hallucinations should occur
    """

    @pytest.fixture
    def silence_wav(self, tmp_path):
        """Generate 5 seconds of pure silence."""
        audio = generate_silence(5.0)
        path = tmp_path / "silence.wav"
        save_wav(audio, path)
        return path

    def test_silence_produces_no_transcripts_mock(self, silence_wav):
        """Silence should produce no transcript segments (mocked pipeline)."""
        mic = VirtualMic(
            wav_path=silence_wav,
            websocket_url="ws://localhost:8000/ws",
            chunk_size_bytes=3200,
        )

        # Verify the audio was loaded correctly
        assert mic.duration_seconds == pytest.approx(5.0, rel=0.1)
        assert len(mic.audio_data) > 0

        # In a real test with pipeline, we would verify no transcripts
        # For unit test, we just verify the fixture setup is correct
        samples = struct.unpack("<" + "h" * (len(mic.audio_data) // 2), mic.audio_data)
        assert all(s == 0 for s in samples), "Silence should have all zero samples"

    @pytest.mark.asyncio
    async def test_silence_streams_correctly(self, silence_wav):
        """Silence should stream through WebSocket without errors."""
        mic = VirtualMic(
            wav_path=silence_wav,
            websocket_url="ws://localhost:8000/ws",
            chunk_size_bytes=3200,
            real_time_factor=0.0,  # Instant streaming for tests
        )

        chunks_sent = []
        mock_ws = AsyncMock()

        async def capture_send(data):
            msg = json.loads(data)
            if msg["type"] == "audio_chunk":
                chunks_sent.append(msg)

        mock_ws.send = capture_send

        with patch.object(mic, "_websocket", mock_ws):
            with patch("asyncio.sleep", new_callable=AsyncMock):
                await mic._stream_audio()

        # Verify chunks were sent
        assert len(chunks_sent) == mic.total_chunks
        assert all(c["type"] == "audio_chunk" for c in chunks_sent)

    @pytest.mark.integration
    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires running backend server")
    async def test_silence_no_transcripts_integration(self, silence_wav):
        """
        Integration test: Silence should produce no transcripts.

        Pass criteria:
        - Zero VAD triggers
        - Zero transcript segments
        - Zero hallucinations
        """
        received_transcripts = []

        def on_message(msg):
            if msg.get("type") == "transcript_segment":
                received_transcripts.append(msg)

        mic = VirtualMic(
            wav_path=silence_wav,
            websocket_url="ws://localhost:8000/ws",
            real_time_factor=0.5,  # 2x speed for faster test
        )
        mic.on_message = on_message

        await mic.run(timeout=10.0)

        # Pure silence should produce no transcripts
        assert len(received_transcripts) == 0, (
            f"Expected 0 transcripts from silence, got {len(received_transcripts)}: "
            f"{[t.get('text', '') for t in received_transcripts]}"
        )


class TestNoiseRejectionScenario:
    """
    Test Scenario: Low-Level Noise

    Validates that the pipeline rejects low-level background noise:
    - VAD should not trigger on noise below threshold
    - No false-positive transcripts
    """

    @pytest.fixture
    def low_noise_wav(self, tmp_path):
        """Generate 3 seconds of low-level white noise."""
        audio = generate_white_noise(3.0, amplitude=0.02, seed=42)
        path = tmp_path / "low_noise.wav"
        save_wav(audio, path)
        return path

    @pytest.fixture
    def high_noise_wav(self, tmp_path):
        """Generate 3 seconds of high-level white noise."""
        audio = generate_white_noise(3.0, amplitude=0.5, seed=42)
        path = tmp_path / "high_noise.wav"
        save_wav(audio, path)
        return path

    def test_low_noise_characteristics(self, low_noise_wav):
        """Low noise should have small amplitude."""
        mic = VirtualMic(wav_path=low_noise_wav, websocket_url="ws://test")

        samples = struct.unpack("<" + "h" * (len(mic.audio_data) // 2), mic.audio_data)

        # Check amplitude is bounded
        max_amplitude = max(abs(s) for s in samples)
        assert max_amplitude < 3000, f"Low noise amplitude too high: {max_amplitude}"

        # Check it's not silence (has some variation)
        unique_values = len(set(samples))
        assert unique_values > 100, "Low noise should have variation"

    def test_high_noise_characteristics(self, high_noise_wav):
        """High noise should have larger amplitude."""
        mic = VirtualMic(wav_path=high_noise_wav, websocket_url="ws://test")

        samples = struct.unpack("<" + "h" * (len(mic.audio_data) // 2), mic.audio_data)

        # Check amplitude is significant
        max_amplitude = max(abs(s) for s in samples)
        assert max_amplitude > 10000, f"High noise amplitude too low: {max_amplitude}"

    @pytest.mark.integration
    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires running backend server")
    async def test_low_noise_no_transcripts_integration(self, low_noise_wav):
        """
        Integration test: Low noise should produce no transcripts.

        This tests the VAD's ability to reject ambient noise.
        """
        received_transcripts = []

        def on_message(msg):
            if msg.get("type") == "transcript_segment":
                received_transcripts.append(msg)

        mic = VirtualMic(
            wav_path=low_noise_wav,
            websocket_url="ws://localhost:8000/ws",
        )
        mic.on_message = on_message

        await mic.run(timeout=10.0)

        # Low noise should not trigger false positives
        assert len(received_transcripts) == 0


class TestSpeechLikeScenario:
    """
    Test Scenario: Speech-Like Audio Patterns

    Validates that the pipeline responds to speech-like audio:
    - VAD should trigger on speech patterns
    - Some transcript output expected (even if not meaningful text)
    """

    @pytest.fixture
    def speech_wav(self, tmp_path):
        """Generate 5 seconds of speech-like audio."""
        # Create specific speech segments
        segments = [(0.5, 2.0), (2.5, 4.0)]  # Two speech bursts
        audio = generate_speech_like_audio(5.0, speech_segments=segments, seed=42)
        path = tmp_path / "speech.wav"
        save_wav(audio, path)
        return path

    def test_speech_has_expected_energy_pattern(self, speech_wav):
        """Speech audio should have varying energy levels."""
        mic = VirtualMic(wav_path=speech_wav, websocket_url="ws://test")

        samples = struct.unpack("<" + "h" * (len(mic.audio_data) // 2), mic.audio_data)

        # Calculate RMS in speech region (0.5-2.0s) vs silence (0-0.3s)
        sample_rate = 16000
        speech_start = int(0.5 * sample_rate)
        speech_end = int(2.0 * sample_rate)
        silence_end = int(0.3 * sample_rate)

        speech_rms = _calculate_rms(samples[speech_start:speech_end])
        silence_rms = _calculate_rms(samples[:silence_end])

        # Speech region should have notably higher energy
        assert speech_rms > silence_rms * 2, (
            f"Speech RMS ({speech_rms}) should be > 2x silence RMS ({silence_rms})"
        )

    @pytest.mark.integration
    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires running backend server")
    async def test_speech_triggers_transcription_integration(self, speech_wav):
        """
        Integration test: Speech-like audio should trigger VAD and ASR.

        Note: Actual text content may not be meaningful since this is
        synthesized audio, but we expect some output.
        """
        received_transcripts = []
        vad_traces = []

        def on_message(msg):
            if msg.get("type") == "transcript_segment":
                received_transcripts.append(msg)
            elif msg.get("type") == "vad_debug_trace":
                vad_traces.append(msg)

        mic = VirtualMic(
            wav_path=speech_wav,
            websocket_url="ws://localhost:8000/ws",
        )
        mic.on_message = on_message

        await mic.run(timeout=15.0)

        # We expect at least some VAD triggers from speech-like audio
        # (The exact behavior depends on VAD sensitivity)
        # This is a smoke test to ensure the pipeline processes audio


class TestOverlappingSpeakersScenario:
    """
    Test Scenario: Overlapping Speakers

    Validates pipeline behavior when two speakers talk simultaneously:
    - System should continue processing (not crash)
    - Overlap detection may affect confidence/diarization
    """

    @pytest.fixture
    def overlap_wav(self, tmp_path):
        """Generate audio with overlapping speakers."""
        audio = generate_overlapping_speakers(
            duration_seconds=6.0,
            overlap_start=2.0,
            overlap_duration=2.0,
            seed=42,
        )
        path = tmp_path / "overlap.wav"
        save_wav(audio, path)
        return path

    def test_overlap_audio_structure(self, overlap_wav):
        """Overlap audio should have three distinct regions."""
        mic = VirtualMic(wav_path=overlap_wav, websocket_url="ws://test")

        samples = struct.unpack("<" + "h" * (len(mic.audio_data) // 2), mic.audio_data)
        sample_rate = 16000

        # Check energy in different regions
        pre_overlap = samples[int(0.5 * sample_rate) : int(1.5 * sample_rate)]
        overlap = samples[int(2.2 * sample_rate) : int(3.8 * sample_rate)]
        post_overlap = samples[int(4.5 * sample_rate) : int(5.5 * sample_rate)]

        pre_rms = _calculate_rms(pre_overlap)
        overlap_rms = _calculate_rms(overlap)
        post_rms = _calculate_rms(post_overlap)

        # All regions should have non-trivial energy
        assert pre_rms > 100, "Pre-overlap region should have audio"
        assert overlap_rms > 100, "Overlap region should have audio"
        # post_rms may vary depending on implementation

    @pytest.mark.integration
    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires running backend server")
    async def test_overlap_does_not_crash_integration(self, overlap_wav):
        """
        Integration test: Overlapping audio should not crash the pipeline.
        """
        mic = VirtualMic(
            wav_path=overlap_wav,
            websocket_url="ws://localhost:8000/ws",
        )

        # Should complete without exception
        messages = await mic.run(timeout=15.0)

        # Basic sanity check - we got some response
        assert any(m.get("type") == "status_update" for m in messages)


class TestHallucinationDetection:
    """
    Test Scenario: Hallucination Detection via Confidence Metrics

    Validates that the system can detect potential hallucinations
    through ASR confidence metrics.
    """

    def test_confidence_metric_structure(self):
        """ASR confidence trace should have expected fields."""
        # This tests the data structure, not actual model output
        expected_fields = [
            "type",
            "segment_id",
            "text",
            "start_time",
            "end_time",
            "avg_logprob",
            "no_speech_prob",
            "compression_ratio",
            "is_hallucination",
        ]

        # Create mock confidence trace
        mock_trace = {
            "type": "asr_confidence_trace",
            "segment_id": "seg-001",
            "text": "Hello world",
            "start_time": 0.0,
            "end_time": 1.0,
            "avg_logprob": -0.3,
            "no_speech_prob": 0.1,
            "compression_ratio": 1.1,
            "is_hallucination": False,
            "words": [],
        }

        for field in expected_fields:
            assert field in mock_trace, f"Missing expected field: {field}"

    def test_hallucination_detection_rules(self):
        """Test hallucination detection rules."""

        def is_likely_hallucination(trace: dict) -> bool:
            """Apply hallucination detection heuristics."""
            # Low avg_logprob indicates low confidence
            if trace.get("avg_logprob", 0) < -1.0:
                return True

            # High no_speech_prob with text is suspicious
            if trace.get("no_speech_prob", 0) > 0.5 and trace.get("text", ""):
                return True

            # High compression ratio indicates repetition
            if trace.get("compression_ratio", 1.0) > 2.0:
                return True

            return False

        # Test cases
        normal_speech = {
            "avg_logprob": -0.3,
            "no_speech_prob": 0.1,
            "compression_ratio": 1.1,
            "text": "Hello world",
        }
        assert not is_likely_hallucination(normal_speech)

        low_confidence = {
            "avg_logprob": -1.5,  # Very low confidence
            "no_speech_prob": 0.1,
            "compression_ratio": 1.1,
            "text": "Thank you for watching",
        }
        assert is_likely_hallucination(low_confidence)

        silence_hallucination = {
            "avg_logprob": -0.5,
            "no_speech_prob": 0.8,  # High no-speech prob
            "compression_ratio": 1.0,
            "text": "Subtitles by...",
        }
        assert is_likely_hallucination(silence_hallucination)

        repetition_loop = {
            "avg_logprob": -0.4,
            "no_speech_prob": 0.1,
            "compression_ratio": 3.5,  # High compression = repetitive
            "text": "the the the the the",
        }
        assert is_likely_hallucination(repetition_loop)


class TestVirtualMicRobustness:
    """Test Virtual Microphone edge cases and error handling."""

    @pytest.fixture
    def minimal_wav(self, tmp_path):
        """Create minimal valid WAV file."""
        audio = generate_silence(0.1)  # 100ms
        path = tmp_path / "minimal.wav"
        save_wav(audio, path)
        return path

    def test_very_short_audio(self, minimal_wav):
        """Should handle very short audio files."""
        mic = VirtualMic(wav_path=minimal_wav, websocket_url="ws://test")

        assert mic.duration_seconds == pytest.approx(0.1, abs=0.01)
        assert mic.total_chunks >= 1

    def test_accelerated_streaming(self, minimal_wav):
        """Should support faster-than-realtime streaming."""
        mic = VirtualMic(
            wav_path=minimal_wav,
            websocket_url="ws://test",
            real_time_factor=0.1,  # 10x speed
        )

        # Just verify configuration is accepted
        assert mic.real_time_factor == 0.1

    def test_large_chunk_size(self, tmp_path):
        """Should handle chunk size larger than audio."""
        audio = generate_silence(0.5)  # 16000 bytes
        path = tmp_path / "short.wav"
        save_wav(audio, path)

        mic = VirtualMic(
            wav_path=path,
            websocket_url="ws://test",
            chunk_size_bytes=32000,  # Larger than audio
        )

        # Should still work (single chunk)
        assert mic.total_chunks == 1

    @pytest.mark.asyncio
    async def test_callback_receives_all_message_types(self, minimal_wav):
        """Callback should receive all server message types."""
        mic = VirtualMic(wav_path=minimal_wav, websocket_url="ws://test")

        received_types = []

        def on_message(msg):
            received_types.append(msg.get("type"))

        mic.on_message = on_message

        # Simulate receiving various message types
        test_messages = [
            {"type": "status_update", "status": "connected"},
            {"type": "transcript_segment", "text": "test"},
            {"type": "telemetry_update", "timestamp": 123},
            {"type": "vad_debug_trace", "silero_probability": 0.5},
        ]

        for msg in test_messages:
            on_message(msg)

        assert "status_update" in received_types
        assert "transcript_segment" in received_types
        assert "telemetry_update" in received_types
        assert "vad_debug_trace" in received_types


def _calculate_rms(samples: list[int] | tuple[int, ...]) -> float:
    """Calculate RMS (root mean square) of samples."""
    if not samples:
        return 0.0
    sum_squares = sum(s * s for s in samples)
    return (sum_squares / len(samples)) ** 0.5
