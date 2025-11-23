"""Tests for Voice Activity Detection (VAD) module.

Following TDD mandate: Write failing tests first, then implement.
"""

import numpy as np
import pytest

from src.vad import SileroVAD


class TestSileroVAD:
    """Test suite for Silero VAD wrapper."""

    @pytest.fixture
    def vad(self):
        """Create VAD instance for testing."""
        return SileroVAD(threshold=0.5)

    def test_silence_detection(self, vad):
        """Test that pure silence is correctly identified as non-speech."""
        # Generate 1 second of silence at 16kHz
        silence = np.zeros(16000, dtype=np.float32)

        result = vad.is_silence(silence)

        assert result is True, "Pure silence should be detected as silence"

    def test_speech_detection(self, vad):
        """Test that speech-like audio is correctly identified."""
        # Generate synthetic speech-like signal (amplitude-modulated sine wave)
        sample_rate = 16000
        duration = 1.0  # 1 second
        t = np.linspace(0, duration, int(sample_rate * duration), dtype=np.float32)

        # Speech has multiple frequency components with amplitude modulation
        speech = (
            np.sin(2 * np.pi * 200 * t) * 0.3 +  # Fundamental frequency
            np.sin(2 * np.pi * 400 * t) * 0.2 +  # First harmonic
            np.sin(2 * np.pi * 800 * t) * 0.1    # Second harmonic
        )
        # Add amplitude modulation to simulate speech envelope
        envelope = np.sin(2 * np.pi * 5 * t) * 0.5 + 0.5
        speech = speech * envelope

        result = vad.is_silence(speech)

        assert result is False, "Speech-like signal should be detected as speech"

    def test_noise_rejection(self, vad):
        """Test that low-level noise is correctly classified as non-speech."""
        # Generate white noise at low amplitude
        sample_rate = 16000
        duration = 1.0
        rng = np.random.default_rng(42)  # Fixed seed for reproducibility
        noise = rng.normal(0, 0.01, int(sample_rate * duration)).astype(np.float32)

        result = vad.is_silence(noise)

        # Low-amplitude noise should be classified as silence
        assert result is True, "Low-amplitude noise should be rejected as non-speech"

    def test_detect_speech_segments(self, vad):
        """Test detection of speech segments with timestamps."""
        # Create 3 seconds of audio: 1s silence, 1s speech, 1s silence
        sample_rate = 16000
        silence_1s = np.zeros(sample_rate, dtype=np.float32)

        # Speech segment (simple tone)
        t = np.linspace(0, 1.0, sample_rate, dtype=np.float32)
        speech = np.sin(2 * np.pi * 300 * t) * 0.5

        # Concatenate
        audio = np.concatenate([silence_1s, speech, silence_1s])

        segments = vad.detect_speech(audio, sample_rate=sample_rate)

        # Should detect approximately 1 segment between 1s and 2s
        assert len(segments) > 0, "Should detect at least one speech segment"

        # Check that detected segment is roughly in the middle
        start, end = segments[0]
        assert 0.5 < start < 1.5, f"Speech start should be ~1s, got {start}s"
        assert 1.5 < end < 2.5, f"Speech end should be ~2s, got {end}s"

    def test_threshold_sensitivity(self):
        """Test that threshold parameter affects detection sensitivity."""
        # Same audio, different thresholds
        sample_rate = 16000
        t = np.linspace(0, 1.0, sample_rate, dtype=np.float32)
        weak_speech = np.sin(2 * np.pi * 300 * t) * 0.1  # Low amplitude

        # Strict threshold (high) should reject weak speech
        strict_vad = SileroVAD(threshold=0.9)
        strict_result = strict_vad.is_silence(weak_speech)

        # Lenient threshold (low) should accept weak speech
        lenient_vad = SileroVAD(threshold=0.1)
        lenient_result = lenient_vad.is_silence(weak_speech)

        assert strict_result is True, "Strict threshold should reject weak speech"
        assert lenient_result is False, "Lenient threshold should accept weak speech"

    def test_empty_audio(self, vad):
        """Test handling of empty audio array."""
        empty = np.array([], dtype=np.float32)

        with pytest.raises(ValueError, match="Audio data cannot be empty"):
            vad.is_silence(empty)

    def test_wrong_dtype(self, vad):
        """Test that non-float32 audio raises an error."""
        wrong_dtype = np.zeros(16000, dtype=np.int16)

        with pytest.raises(ValueError, match="Audio data must be float32"):
            vad.is_silence(wrong_dtype)

    def test_batch_processing(self, vad):
        """Test that VAD can process audio in chunks efficiently."""
        # Simulate streaming: 10 chunks of 0.5s each
        sample_rate = 16000
        chunk_duration = 0.5
        chunk_size = int(sample_rate * chunk_duration)

        results = []
        for i in range(10):
            # Alternate between silence and speech
            if i % 2 == 0:
                chunk = np.zeros(chunk_size, dtype=np.float32)
            else:
                t = np.linspace(0, chunk_duration, chunk_size, dtype=np.float32)
                chunk = np.sin(2 * np.pi * 300 * t) * 0.5

            results.append(vad.is_silence(chunk))

        # Should alternate: silence, speech, silence, speech, ...
        expected = [True, False, True, False, True, False, True, False, True, False]
        assert results == expected, "Batch processing should correctly alternate"
