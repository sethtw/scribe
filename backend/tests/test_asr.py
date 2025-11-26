"""Tests for Automatic Speech Recognition (ASR) module.

Following TDD mandate: Write failing tests first, then implement.
"""

import time
from pathlib import Path

import numpy as np
import pytest

from src.asr import WhisperASR
from src.types import TranscriptSegment


class TestWhisperASR:
    """Test suite for Faster-Whisper ASR wrapper."""

    @pytest.fixture
    def asr(self):
        """Create ASR instance for testing.

        Note: Uses 'tiny' model for fast testing. Production uses 'large-v2'.
        """
        return WhisperASR(model_size="tiny", device="cpu", compute_type="float32")

    @pytest.fixture
    def sample_audio(self):
        """Generate simple audio for testing (sine wave tone)."""
        sample_rate = 16000
        duration = 2.0  # 2 seconds
        frequency = 440  # A4 note

        t = np.linspace(0, duration, int(sample_rate * duration), dtype=np.float32)
        audio = np.sin(2 * np.pi * frequency * t) * 0.3

        return audio, sample_rate

    def test_transcribe_simple_phrase(self, asr):
        """Test transcription of a simple known phrase.

        Note: This test will use synthetic audio in production.
        For now, we test the API contract.
        """
        # Generate 1 second of audio (will be silent, but tests the API)
        audio = np.zeros(16000, dtype=np.float32)

        segments = asr.transcribe(audio)

        # Contract checks
        assert isinstance(segments, list), "Should return list of segments"
        assert all(isinstance(s, TranscriptSegment) for s in segments), \
            "All items should be TranscriptSegment"

    def test_transcribe_with_prompt(self, asr):
        """Test that initial_prompt is accepted and doesn't crash."""
        audio = np.zeros(16000, dtype=np.float32)

        # D&D vocabulary prompt
        prompt = "D&D session with Tiefling, Paladin, initiative, saving throw"

        segments = asr.transcribe(audio, initial_prompt=prompt)

        # Should not crash and return valid structure
        assert isinstance(segments, list)

    def test_fantasy_vocabulary(self, asr):
        """Test handling of fantasy vocabulary terms.

        Note: This test documents the requirement. In practice, we'd use
        audio with these words spoken, but for unit testing we verify
        the prompt mechanism works.
        """
        audio = np.zeros(16000, dtype=np.float32)

        fantasy_terms = [
            "Tiefling", "Aarakocra", "Faerûn", "Paladin",
            "initiative", "saving throw", "dexterity"
        ]
        prompt = f"Dungeons & Dragons session. Vocabulary: {', '.join(fantasy_terms)}"

        # Should not crash with fantasy vocabulary
        segments = asr.transcribe(audio, initial_prompt=prompt)
        assert isinstance(segments, list)

    def test_rtf_benchmark(self, asr):
        """Test Real-Time Factor (RTF) performance.

        RTF = processing_time / audio_duration
        RTF < 1.0 means real-time capable.
        """
        # Generate 5 seconds of audio
        sample_rate = 16000
        duration = 5.0
        audio = np.zeros(int(sample_rate * duration), dtype=np.float32)

        start_time = time.time()
        segments = asr.transcribe(audio)
        processing_time = time.time() - start_time

        rtf = processing_time / duration

        # Document RTF in test output
        print(f"\n  RTF: {rtf:.3f} (processing {processing_time:.2f}s for {duration}s audio)")

        # RTF should be < 5.0 even for CPU tiny model
        assert rtf < 5.0, f"RTF too high: {rtf:.3f} (should be < 5.0 for tiny model on CPU)"

    def test_get_model_info(self, asr):
        """Test retrieval of model configuration info."""
        info = asr.get_model_info()

        # ModelInfo is a dataclass - use attribute access
        assert info.name == "tiny"
        assert info.device == "cpu"
        assert info.compute_type == "float32"

        # Also verify to_dict() works
        info_dict = info.to_dict()
        assert "name" in info_dict
        assert "device" in info_dict
        assert "compute_type" in info_dict

    def test_empty_audio(self, asr):
        """Test handling of empty audio array."""
        empty = np.array([], dtype=np.float32)

        segments = asr.transcribe(empty)

        # Should return empty list, not crash
        assert segments == []

    def test_short_audio(self, asr):
        """Test handling of very short audio (< 1 second)."""
        # 0.5 seconds
        audio = np.zeros(8000, dtype=np.float32)

        segments = asr.transcribe(audio)

        # Should handle gracefully
        assert isinstance(segments, list)

    def test_long_audio(self, asr):
        """Test handling of longer audio (30 seconds)."""
        # 30 seconds
        sample_rate = 16000
        duration = 30.0
        audio = np.zeros(int(sample_rate * duration), dtype=np.float32)

        segments = asr.transcribe(audio)

        # Should handle gracefully without memory issues
        assert isinstance(segments, list)

    def test_segment_timestamps_validity(self, asr):
        """Test that returned segments have valid timestamps."""
        # 10 seconds of audio
        audio = np.zeros(160000, dtype=np.float32)

        segments = asr.transcribe(audio)

        for seg in segments:
            # Timestamps should be non-negative
            assert seg.start >= 0, f"start should be >= 0, got {seg.start}"
            assert seg.end > seg.start, f"end should be > start, got {seg.end} <= {seg.start}"

            # Timestamps should be within audio duration
            assert seg.start < 10.0, f"start should be < 10s, got {seg.start}"
            assert seg.end <= 10.0, f"end should be <= 10s, got {seg.end}"

            # Confidence should be in [0, 1]
            assert 0.0 <= seg.confidence <= 1.0, \
                f"confidence should be in [0, 1], got {seg.confidence}"

    def test_language_parameter(self):
        """Test that language parameter is respected."""
        # English-only model
        asr_en = WhisperASR(
            model_size="tiny.en",
            device="cpu",
            compute_type="float32",
            language="en"
        )

        # Language is stored on the ASR instance, not in ModelInfo
        assert asr_en.language == "en"

        # ModelInfo should still be valid
        info = asr_en.get_model_info()
        assert info.name == "tiny.en"
        assert info.device == "cpu"

    def test_vad_integration(self, asr):
        """Test that VAD filtering can be enabled."""
        # Create audio with silence at start and end
        sample_rate = 16000
        silence = np.zeros(sample_rate, dtype=np.float32)  # 1s silence
        tone = np.sin(
            2 * np.pi * 440 * np.linspace(0, 1, sample_rate, dtype=np.float32)
        ) * 0.3  # 1s tone

        audio = np.concatenate([silence, tone, silence])

        # Transcribe with VAD enabled
        segments = asr.transcribe(audio, vad_filter=True)

        # Should handle VAD gracefully
        assert isinstance(segments, list)

    def test_batch_consistency(self, asr):
        """Test that repeated transcriptions of same audio are consistent."""
        audio = np.zeros(16000, dtype=np.float32)

        results1 = asr.transcribe(audio)
        results2 = asr.transcribe(audio)

        # Results should be identical (deterministic)
        assert len(results1) == len(results2)
        for seg1, seg2 in zip(results1, results2):
            assert seg1.text == seg2.text
            assert abs(seg1.start - seg2.start) < 0.01  # Allow tiny float diff
            assert abs(seg1.end - seg2.end) < 0.01
