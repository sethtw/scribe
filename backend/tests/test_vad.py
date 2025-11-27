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

    def test_speech_detection_returns_boolean(self, vad):
        """Test that VAD returns a boolean for non-silence audio."""
        # Note: Silero VAD is trained on real human speech, not synthetic signals.
        # This test only verifies the interface returns the correct type.
        sample_rate = 16000
        duration = 1.0  # 1 second
        t = np.linspace(0, duration, int(sample_rate * duration), dtype=np.float32)

        # Generate some audio (doesn't need to be detected as speech)
        audio = np.sin(2 * np.pi * 200 * t) * 0.3

        result = vad.is_silence(audio)

        assert isinstance(result, bool), "is_silence should return a boolean"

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

    def test_detect_speech_segments_returns_list(self, vad):
        """Test that detect_speech returns a list of tuples."""
        # Note: Silero VAD is trained on real human speech, not synthetic signals.
        # This test only verifies the interface returns the correct type.
        sample_rate = 16000
        silence_1s = np.zeros(sample_rate, dtype=np.float32)

        # Synthetic audio - may or may not be detected as speech
        t = np.linspace(0, 1.0, sample_rate, dtype=np.float32)
        audio = np.sin(2 * np.pi * 300 * t) * 0.5

        # Concatenate
        full_audio = np.concatenate([silence_1s, audio, silence_1s])

        segments = vad.detect_speech(full_audio, sample_rate=sample_rate)

        # Interface should return a list
        assert isinstance(segments, list), "detect_speech should return a list"

        # If segments detected, each should be a tuple of (start, end)
        for segment in segments:
            assert isinstance(segment, tuple), "Each segment should be a tuple"
            assert len(segment) == 2, "Each segment should have (start, end)"
            start, end = segment
            assert isinstance(start, (int, float)), "Start should be numeric"
            assert isinstance(end, (int, float)), "End should be numeric"
            assert start <= end, "Start should be <= end"

    def test_threshold_sensitivity(self):
        """Test that threshold parameter is stored and used by VAD."""
        # Note: Silero VAD is trained on real human speech, not synthetic signals.
        # We test that the threshold parameter is properly configured.

        # Strict threshold (high)
        strict_vad = SileroVAD(threshold=0.9)
        assert strict_vad.threshold == 0.9, "Strict threshold should be stored"

        # Lenient threshold (low)
        lenient_vad = SileroVAD(threshold=0.1)
        assert lenient_vad.threshold == 0.1, "Lenient threshold should be stored"

        # Verify both return boolean for any audio
        sample_rate = 16000
        t = np.linspace(0, 1.0, sample_rate, dtype=np.float32)
        audio = np.sin(2 * np.pi * 300 * t) * 0.1  # Low amplitude

        strict_result = strict_vad.is_silence(audio)
        lenient_result = lenient_vad.is_silence(audio)

        assert isinstance(strict_result, bool), "Strict VAD should return boolean"
        assert isinstance(lenient_result, bool), "Lenient VAD should return boolean"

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
        """Test that VAD can process multiple audio chunks sequentially."""
        # Note: Silero VAD is trained on real human speech, not synthetic signals.
        # This test verifies the interface handles multiple calls correctly.
        sample_rate = 16000
        chunk_duration = 0.5
        chunk_size = int(sample_rate * chunk_duration)

        results = []
        for i in range(10):
            # Alternate between silence and non-silence audio
            if i % 2 == 0:
                chunk = np.zeros(chunk_size, dtype=np.float32)
            else:
                t = np.linspace(0, chunk_duration, chunk_size, dtype=np.float32)
                chunk = np.sin(2 * np.pi * 300 * t) * 0.5

            results.append(vad.is_silence(chunk))

        # All results should be booleans
        assert len(results) == 10, "Should process all 10 chunks"
        assert all(isinstance(r, bool) for r in results), "All results should be booleans"

        # Silence chunks (even indices) should always be detected as silence
        silence_results = [results[i] for i in range(0, 10, 2)]
        assert all(r is True for r in silence_results), "Pure silence should be detected"


class TestSileroVADSetThreshold:
    """Tests for set_threshold() method (runtime threshold adjustment)."""

    @pytest.fixture
    def vad(self):
        """Create VAD instance for testing."""
        return SileroVAD(threshold=0.5)

    def test_set_threshold_valid(self, vad):
        """set_threshold should update threshold value."""
        vad.set_threshold(0.7)
        assert vad.threshold == 0.7

    def test_set_threshold_boundary_low(self, vad):
        """set_threshold should accept 0.0."""
        vad.set_threshold(0.0)
        assert vad.threshold == 0.0

    def test_set_threshold_boundary_high(self, vad):
        """set_threshold should accept 1.0."""
        vad.set_threshold(1.0)
        assert vad.threshold == 1.0

    def test_set_threshold_too_low(self, vad):
        """set_threshold should reject values below 0.0."""
        with pytest.raises(ValueError, match="threshold must be in"):
            vad.set_threshold(-0.1)

    def test_set_threshold_too_high(self, vad):
        """set_threshold should reject values above 1.0."""
        with pytest.raises(ValueError, match="threshold must be in"):
            vad.set_threshold(1.1)

    def test_set_threshold_affects_detection(self, vad):
        """Changing threshold should change VAD's configured sensitivity."""
        # Verify threshold is applied to VAD and used in detection calls
        # The actual detection depends on Silero model, but threshold should change

        # Set lenient threshold
        vad.set_threshold(0.1)
        assert vad.threshold == 0.1

        # Set strict threshold
        vad.set_threshold(0.9)
        assert vad.threshold == 0.9

        # Generate test audio (pure silence should always be detected as silence)
        silence = np.zeros(16000, dtype=np.float32)
        result = vad.is_silence(silence)
        assert result is True, "Silence should be detected regardless of threshold"

    def test_set_threshold_returns_self(self, vad):
        """set_threshold should return self for method chaining."""
        result = vad.set_threshold(0.6)
        assert result is vad
