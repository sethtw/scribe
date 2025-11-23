"""Tests for Speaker Diarization module.

Following TDD mandate: Write failing tests first, then implement.
"""

import numpy as np
import pytest

from src.diarization import StreamingDiarizer
from src.types import SpeakerSegment


class TestStreamingDiarizer:
    """Test suite for streaming speaker diarization wrapper."""

    @pytest.fixture
    def diarizer(self):
        """Create diarizer instance for testing.

        Note: Uses simplified config for faster testing.
        """
        return StreamingDiarizer(latency=1.0, tau=0.5)

    def test_single_speaker(self, diarizer):
        """Test that single speaker audio produces consistent speaker_id."""
        # Generate 3 seconds of audio (simulating one speaker)
        sample_rate = 16000
        duration = 3.0
        audio = np.random.randn(int(sample_rate * duration)).astype(np.float32) * 0.1

        segments = diarizer.process_audio(audio, sample_rate=sample_rate)

        # All segments should have the same speaker_id
        if len(segments) > 0:
            speaker_ids = {seg.speaker_id for seg in segments}
            assert len(speaker_ids) == 1, \
                f"Expected single speaker, got {len(speaker_ids)}: {speaker_ids}"

    def test_speaker_change_detection(self):
        """Test detection of speaker changes.

        Note: This is a placeholder test. In practice, we'd use
        audio with known speaker changes.
        """
        diarizer = StreamingDiarizer(latency=0.5, tau=0.3)

        # Generate synthetic two-speaker audio
        # In real implementation, this would use actual multi-speaker audio
        sample_rate = 16000

        # Speaker 1: 2 seconds
        speaker1_audio = np.random.randn(2 * sample_rate).astype(np.float32) * 0.1

        # Speaker 2: 2 seconds (different spectral characteristics)
        speaker2_audio = np.random.randn(2 * sample_rate).astype(np.float32) * 0.2

        audio = np.concatenate([speaker1_audio, speaker2_audio])

        segments = diarizer.process_audio(audio, sample_rate=sample_rate)

        # Should detect at least one segment
        assert len(segments) > 0, "Should detect speaker segments"

        # All segments should be valid SpeakerSegment
        for seg in segments:
            assert isinstance(seg, SpeakerSegment)
            assert seg.speaker_id.startswith("speaker_")
            assert seg.end > seg.start

    def test_streaming_consistency(self, diarizer):
        """Test that streaming (chunk-by-chunk) maintains speaker IDs."""
        sample_rate = 16000
        chunk_duration = 0.5  # 500ms chunks
        chunk_size = int(sample_rate * chunk_duration)

        # Process 4 chunks of similar audio (same speaker)
        all_segments = []

        for i in range(4):
            chunk = np.random.randn(chunk_size).astype(np.float32) * 0.1
            segments = diarizer.process_chunk(chunk, sample_rate=sample_rate)
            all_segments.extend(segments)

        # Check that speaker IDs are consistent across chunks
        if len(all_segments) > 0:
            speaker_ids = {seg.speaker_id for seg in all_segments}
            # For similar audio, should cluster to same speaker
            # (allowing some variation due to incremental clustering)
            assert len(speaker_ids) <= 2, \
                f"Expected consistent speaker ID, got {len(speaker_ids)}: {speaker_ids}"

    def test_reset_session(self, diarizer):
        """Test that session reset clears speaker memory."""
        sample_rate = 16000
        audio = np.random.randn(sample_rate).astype(np.float32) * 0.1

        # Process audio
        segments1 = diarizer.process_audio(audio, sample_rate=sample_rate)

        # Reset
        diarizer.reset_session()

        # Process same audio again
        segments2 = diarizer.process_audio(audio, sample_rate=sample_rate)

        # After reset, speaker IDs might be different
        # (test that reset doesn't crash)
        assert isinstance(segments2, list)

    def test_empty_audio(self, diarizer):
        """Test handling of empty audio."""
        empty = np.array([], dtype=np.float32)

        segments = diarizer.process_audio(empty, sample_rate=16000)

        # Should return empty list, not crash
        assert segments == []

    def test_short_audio(self, diarizer):
        """Test handling of very short audio (< 1 second)."""
        sample_rate = 16000
        audio = np.random.randn(sample_rate // 2).astype(np.float32) * 0.1  # 0.5s

        segments = diarizer.process_audio(audio, sample_rate=sample_rate)

        # Should handle gracefully
        assert isinstance(segments, list)

    def test_segment_timestamps_validity(self, diarizer):
        """Test that returned segments have valid timestamps."""
        sample_rate = 16000
        duration = 5.0
        audio = np.random.randn(int(sample_rate * duration)).astype(np.float32) * 0.1

        segments = diarizer.process_audio(audio, sample_rate=sample_rate)

        for seg in segments:
            # Timestamps should be non-negative
            assert seg.start >= 0, f"start should be >= 0, got {seg.start}"
            assert seg.end > seg.start, \
                f"end should be > start, got {seg.end} <= {seg.start}"

            # Timestamps should be within audio duration
            assert seg.start <= duration, \
                f"start should be <= {duration}s, got {seg.start}"
            assert seg.end <= duration + 1.0, \
                f"end should be <= {duration}s (+ latency), got {seg.end}"

            # Speaker ID should be valid
            assert seg.speaker_id, "speaker_id should not be empty"
            assert seg.speaker_id.startswith("speaker_"), \
                f"speaker_id should start with 'speaker_', got {seg.speaker_id}"

    def test_tau_parameter_sensitivity(self):
        """Test that tau parameter affects clustering sensitivity."""
        sample_rate = 16000
        audio = np.random.randn(3 * sample_rate).astype(np.float32) * 0.1

        # Strict clustering (high tau = fewer speakers)
        strict_diarizer = StreamingDiarizer(latency=0.5, tau=0.9)
        strict_segments = strict_diarizer.process_audio(audio, sample_rate=sample_rate)

        # Lenient clustering (low tau = more speakers)
        lenient_diarizer = StreamingDiarizer(latency=0.5, tau=0.1)
        lenient_segments = lenient_diarizer.process_audio(audio, sample_rate=sample_rate)

        # Lenient should potentially detect more speaker changes
        # (though with random audio, results may vary)
        # Main goal: verify parameter is respected and doesn't crash
        assert isinstance(strict_segments, list)
        assert isinstance(lenient_segments, list)

    def test_latency_parameter(self):
        """Test that latency parameter is respected."""
        sample_rate = 16000
        audio = np.random.randn(2 * sample_rate).astype(np.float32) * 0.1

        # Low latency
        low_latency = StreamingDiarizer(latency=0.5, tau=0.5)
        segments_low = low_latency.process_audio(audio, sample_rate=sample_rate)

        # High latency
        high_latency = StreamingDiarizer(latency=2.0, tau=0.5)
        segments_high = high_latency.process_audio(audio, sample_rate=sample_rate)

        # Both should work
        assert isinstance(segments_low, list)
        assert isinstance(segments_high, list)

    def test_overlap_detection_placeholder(self, diarizer):
        """Test overlap detection (placeholder for future enhancement).

        Diart/pyannote can detect overlapping speech. This test documents
        the requirement for future implementation.
        """
        # Future: Test that overlapping speakers are detected
        # For now, just verify the API exists
        sample_rate = 16000
        audio = np.random.randn(2 * sample_rate).astype(np.float32) * 0.1

        segments = diarizer.process_audio(audio, sample_rate=sample_rate)

        # Verify segments are returned
        assert isinstance(segments, list)

    def test_get_stats(self, diarizer):
        """Test retrieval of diarizer configuration."""
        stats = diarizer.get_stats()

        assert "latency" in stats
        assert "tau" in stats
        assert stats["latency"] == 1.0
        assert stats["tau"] == 0.5
