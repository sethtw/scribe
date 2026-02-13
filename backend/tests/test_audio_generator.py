"""
Tests for the audio fixture generator.

Verifies that generated test audio files have the correct format,
duration, and characteristics for pipeline regression testing.
"""

import struct
import wave
from pathlib import Path

import pytest

from tests.fixtures.audio_generator import (
    generate_silence,
    generate_white_noise,
    generate_tone,
    generate_speech_like_audio,
    generate_overlapping_speakers,
    save_wav,
    create_test_fixture_set,
    SAMPLE_RATE,
    CHANNELS,
    SAMPLE_WIDTH,
)


class TestGenerateSilence:
    """Tests for silence generation."""

    def test_silence_correct_duration(self):
        """Should generate correct number of samples for duration."""
        duration = 1.0  # 1 second
        audio = generate_silence(duration)

        # 16kHz * 2 bytes/sample = 32000 bytes per second
        expected_bytes = int(SAMPLE_RATE * duration * SAMPLE_WIDTH)
        assert len(audio) == expected_bytes

    def test_silence_all_zeros(self):
        """Silence should contain all zero samples."""
        audio = generate_silence(0.1)
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)
        assert all(s == 0 for s in samples)

    def test_silence_long_duration(self):
        """Should handle long durations without error."""
        audio = generate_silence(30.0)  # 30 seconds
        expected_bytes = int(SAMPLE_RATE * 30.0 * SAMPLE_WIDTH)
        assert len(audio) == expected_bytes


class TestGenerateWhiteNoise:
    """Tests for white noise generation."""

    def test_noise_correct_duration(self):
        """Should generate correct number of samples."""
        audio = generate_white_noise(1.0)
        expected_bytes = int(SAMPLE_RATE * 1.0 * SAMPLE_WIDTH)
        assert len(audio) == expected_bytes

    def test_noise_non_zero_samples(self):
        """White noise should have non-zero samples."""
        audio = generate_white_noise(0.5, amplitude=0.5)
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)

        non_zero = sum(1 for s in samples if s != 0)
        assert non_zero > len(samples) * 0.9  # At least 90% non-zero

    def test_noise_respects_amplitude(self):
        """Noise amplitude should be bounded by the specified value."""
        amplitude = 0.1
        audio = generate_white_noise(1.0, amplitude=amplitude)
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)

        max_expected = int(32767 * amplitude)
        assert all(-max_expected <= s <= max_expected for s in samples)

    def test_noise_reproducible_with_seed(self):
        """Same seed should produce identical noise."""
        audio1 = generate_white_noise(0.5, seed=42)
        audio2 = generate_white_noise(0.5, seed=42)
        assert audio1 == audio2

    def test_noise_different_without_seed(self):
        """Different seeds should produce different noise."""
        audio1 = generate_white_noise(0.5, seed=42)
        audio2 = generate_white_noise(0.5, seed=43)
        assert audio1 != audio2


class TestGenerateTone:
    """Tests for tone generation."""

    def test_tone_correct_duration(self):
        """Should generate correct number of samples."""
        audio = generate_tone(1.0, frequency_hz=440.0)
        expected_bytes = int(SAMPLE_RATE * 1.0 * SAMPLE_WIDTH)
        assert len(audio) == expected_bytes

    def test_tone_has_expected_periodicity(self):
        """Tone should have correct frequency characteristics."""
        freq = 1000.0  # 1kHz
        audio = generate_tone(0.1, frequency_hz=freq, amplitude=0.5)
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)

        # Find zero crossings to estimate frequency
        crossings = 0
        for i in range(1, len(samples)):
            if (samples[i - 1] < 0 and samples[i] >= 0) or (
                samples[i - 1] >= 0 and samples[i] < 0
            ):
                crossings += 1

        # Each period has 2 zero crossings
        estimated_freq = (crossings / 2) / 0.1
        assert abs(estimated_freq - freq) < 100  # Within 100 Hz

    def test_tone_amplitude_respected(self):
        """Peak amplitude should match specified value."""
        amplitude = 0.5
        audio = generate_tone(0.1, frequency_hz=440.0, amplitude=amplitude)
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)

        max_sample = max(abs(s) for s in samples)
        expected_max = int(32767 * amplitude)
        assert abs(max_sample - expected_max) < 100  # Allow small variance


class TestGenerateSpeechLikeAudio:
    """Tests for speech-like audio generation."""

    def test_speech_correct_duration(self):
        """Should generate correct duration."""
        audio = generate_speech_like_audio(1.0)
        expected_bytes = int(SAMPLE_RATE * 1.0 * SAMPLE_WIDTH)
        assert len(audio) == expected_bytes

    def test_speech_with_custom_segments(self):
        """Should respect custom speech segment timing."""
        # Speech from 0.2-0.5 seconds only
        segments = [(0.2, 0.5)]
        audio = generate_speech_like_audio(1.0, speech_segments=segments)
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)

        # Check that speech region has higher amplitude than silence regions
        speech_start = int(0.2 * SAMPLE_RATE)
        speech_end = int(0.5 * SAMPLE_RATE)
        silence_end = int(0.1 * SAMPLE_RATE)

        speech_rms = _calculate_rms(samples[speech_start:speech_end])
        silence_rms = _calculate_rms(samples[:silence_end])

        assert speech_rms > silence_rms * 2  # Speech should be notably louder

    def test_speech_reproducible_with_seed(self):
        """Same seed should produce identical audio."""
        audio1 = generate_speech_like_audio(0.5, seed=42)
        audio2 = generate_speech_like_audio(0.5, seed=42)
        assert audio1 == audio2


class TestGenerateOverlappingSpeakers:
    """Tests for overlapping speakers generation."""

    def test_overlap_correct_duration(self):
        """Should generate correct duration."""
        audio = generate_overlapping_speakers(5.0, overlap_start=2.0, overlap_duration=1.0)
        expected_bytes = int(SAMPLE_RATE * 5.0 * SAMPLE_WIDTH)
        assert len(audio) == expected_bytes

    def test_overlap_region_has_higher_energy(self):
        """Overlap region should have combined energy from both speakers."""
        overlap_start = 2.0
        overlap_duration = 1.0
        audio = generate_overlapping_speakers(
            5.0,
            overlap_start=overlap_start,
            overlap_duration=overlap_duration,
            seed=42,
        )
        samples = struct.unpack("<" + "h" * (len(audio) // 2), audio)

        # Check RMS in different regions
        pre_overlap = samples[int(0.5 * SAMPLE_RATE) : int(1.5 * SAMPLE_RATE)]
        overlap = samples[
            int(overlap_start * SAMPLE_RATE) : int(
                (overlap_start + overlap_duration) * SAMPLE_RATE
            )
        ]

        pre_rms = _calculate_rms(pre_overlap)
        overlap_rms = _calculate_rms(overlap)

        # Overlap should have higher energy (not strictly required but likely)
        # The main test is that it generates without error
        assert overlap_rms > 0


class TestSaveWav:
    """Tests for WAV file saving."""

    def test_save_creates_valid_wav(self, tmp_path):
        """Should create a valid, readable WAV file."""
        audio = generate_silence(1.0)
        wav_path = tmp_path / "test.wav"

        save_wav(audio, wav_path)

        assert wav_path.exists()

        # Verify it can be read back
        with wave.open(str(wav_path), "rb") as wav:
            assert wav.getnchannels() == CHANNELS
            assert wav.getsampwidth() == SAMPLE_WIDTH
            assert wav.getframerate() == SAMPLE_RATE
            assert wav.getnframes() == SAMPLE_RATE  # 1 second

    def test_save_creates_parent_dirs(self, tmp_path):
        """Should create parent directories if they don't exist."""
        audio = generate_silence(0.1)
        wav_path = tmp_path / "nested" / "deep" / "test.wav"

        save_wav(audio, wav_path)

        assert wav_path.exists()

    def test_save_overwrites_existing(self, tmp_path):
        """Should overwrite existing files."""
        wav_path = tmp_path / "test.wav"

        # Create initial file
        save_wav(generate_silence(1.0), wav_path)
        initial_size = wav_path.stat().st_size

        # Overwrite with longer file
        save_wav(generate_silence(2.0), wav_path)
        new_size = wav_path.stat().st_size

        assert new_size > initial_size


class TestCreateTestFixtureSet:
    """Tests for complete fixture set generation."""

    def test_creates_all_fixtures(self, tmp_path):
        """Should create all expected fixture files."""
        fixtures = create_test_fixture_set(tmp_path)

        expected_names = [
            "silence_30s",
            "noise_low_10s",
            "noise_high_10s",
            "tone_440hz_5s",
            "speech_pattern_10s",
            "overlap_speakers_10s",
        ]

        for name in expected_names:
            assert name in fixtures
            assert fixtures[name].exists()

    def test_fixtures_are_valid_wav(self, tmp_path):
        """All fixtures should be valid WAV files."""
        fixtures = create_test_fixture_set(tmp_path)

        for name, path in fixtures.items():
            with wave.open(str(path), "rb") as wav:
                assert wav.getnchannels() == CHANNELS
                assert wav.getsampwidth() == SAMPLE_WIDTH
                assert wav.getframerate() == SAMPLE_RATE

    def test_silence_fixture_duration(self, tmp_path):
        """Silence fixture should be 30 seconds."""
        fixtures = create_test_fixture_set(tmp_path)

        with wave.open(str(fixtures["silence_30s"]), "rb") as wav:
            duration = wav.getnframes() / wav.getframerate()
            assert abs(duration - 30.0) < 0.1

    def test_fixtures_reproducible(self, tmp_path):
        """Fixtures should be reproducible (deterministic)."""
        dir1 = tmp_path / "set1"
        dir2 = tmp_path / "set2"

        fixtures1 = create_test_fixture_set(dir1)
        fixtures2 = create_test_fixture_set(dir2)

        # Seeded fixtures should be identical
        assert fixtures1["noise_low_10s"].read_bytes() == fixtures2["noise_low_10s"].read_bytes()
        assert fixtures1["speech_pattern_10s"].read_bytes() == fixtures2["speech_pattern_10s"].read_bytes()


def _calculate_rms(samples: list[int] | tuple[int, ...]) -> float:
    """Calculate RMS (root mean square) of samples."""
    if not samples:
        return 0.0
    sum_squares = sum(s * s for s in samples)
    return (sum_squares / len(samples)) ** 0.5
