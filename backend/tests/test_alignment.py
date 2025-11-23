"""Tests for temporal alignment of transcripts and speaker segments.

Following TDD mandate: Write failing tests first, then implement.
"""

import pytest

from src.alignment import align_transcript_with_speakers, calculate_overlap_duration
from src.types import TranscriptSegment, SpeakerSegment, AlignedSegment


class TestAlignment:
    """Test suite for transcript-speaker alignment logic."""

    def test_simple_alignment(self):
        """Test perfect alignment: transcript fully within one speaker segment."""
        transcript = [
            TranscriptSegment(start=1.0, end=2.0, text="Hello world", confidence=0.95)
        ]

        speakers = [
            SpeakerSegment(start=0.0, end=3.0, speaker_id="speaker_0")
        ]

        aligned = align_transcript_with_speakers(transcript, speakers)

        assert len(aligned) == 1
        assert aligned[0].text == "Hello world"
        assert aligned[0].speaker_id == "speaker_0"
        assert aligned[0].start == 1.0
        assert aligned[0].end == 2.0
        assert aligned[0].confidence == 0.95
        assert aligned[0].is_overlap is False

    def test_voting_mechanism(self):
        """Test voting when transcript spans multiple speakers."""
        # Transcript from 1.0 to 3.0 seconds
        transcript = [
            TranscriptSegment(start=1.0, end=3.0, text="I attack the goblin", confidence=0.9)
        ]

        # Two speakers: first speaks for 1.5s, second for 0.5s
        speakers = [
            SpeakerSegment(start=0.0, end=2.5, speaker_id="speaker_0"),  # 1.5s overlap
            SpeakerSegment(start=2.5, end=4.0, speaker_id="speaker_1"),  # 0.5s overlap
        ]

        aligned = align_transcript_with_speakers(transcript, speakers)

        assert len(aligned) == 1
        # Should assign to speaker_0 (majority: 1.5s vs 0.5s)
        assert aligned[0].speaker_id == "speaker_0"
        assert aligned[0].text == "I attack the goblin"

    def test_overlap_flagging(self):
        """Test detection of overlapping speakers."""
        # Transcript during period with overlapping speakers
        transcript = [
            TranscriptSegment(start=1.0, end=2.0, text="Wait!", confidence=0.85)
        ]

        # Two speakers talking simultaneously
        speakers = [
            SpeakerSegment(start=0.5, end=2.5, speaker_id="speaker_0"),
            SpeakerSegment(start=0.5, end=2.5, speaker_id="speaker_1"),  # Overlap
        ]

        aligned = align_transcript_with_speakers(
            transcript,
            speakers,
            overlap_threshold=0.5
        )

        assert len(aligned) == 1
        # Should flag as overlap
        assert aligned[0].is_overlap is True

    def test_no_speaker_assignment(self):
        """Test handling when no speaker is active during transcript."""
        transcript = [
            TranscriptSegment(start=5.0, end=6.0, text="Mystery text", confidence=0.8)
        ]

        speakers = [
            SpeakerSegment(start=0.0, end=3.0, speaker_id="speaker_0"),
            SpeakerSegment(start=7.0, end=10.0, speaker_id="speaker_1"),
        ]

        aligned = align_transcript_with_speakers(transcript, speakers)

        assert len(aligned) == 1
        # Should assign to "unknown" speaker
        assert aligned[0].speaker_id == "unknown"
        assert aligned[0].text == "Mystery text"

    def test_multiple_transcripts(self):
        """Test alignment of multiple transcript segments."""
        transcripts = [
            TranscriptSegment(start=1.0, end=2.0, text="First", confidence=0.9),
            TranscriptSegment(start=2.5, end=3.5, text="Second", confidence=0.85),
            TranscriptSegment(start=4.0, end=5.0, text="Third", confidence=0.92),
        ]

        speakers = [
            SpeakerSegment(start=0.0, end=2.5, speaker_id="speaker_0"),
            SpeakerSegment(start=2.5, end=6.0, speaker_id="speaker_1"),
        ]

        aligned = align_transcript_with_speakers(transcripts, speakers)

        assert len(aligned) == 3
        assert aligned[0].speaker_id == "speaker_0"  # 1-2s
        assert aligned[1].speaker_id == "speaker_1"  # 2.5-3.5s
        assert aligned[2].speaker_id == "speaker_1"  # 4-5s

    def test_calculate_overlap_duration_full_overlap(self):
        """Test overlap calculation for fully overlapping segments."""
        seg1_start, seg1_end = 1.0, 3.0
        seg2_start, seg2_end = 0.5, 3.5

        overlap = calculate_overlap_duration(seg1_start, seg1_end, seg2_start, seg2_end)

        # Full 2 second overlap
        assert overlap == 2.0

    def test_calculate_overlap_duration_partial(self):
        """Test overlap calculation for partially overlapping segments."""
        seg1_start, seg1_end = 1.0, 3.0
        seg2_start, seg2_end = 2.0, 4.0

        overlap = calculate_overlap_duration(seg1_start, seg1_end, seg2_start, seg2_end)

        # 1 second overlap (2.0 - 3.0)
        assert overlap == 1.0

    def test_calculate_overlap_duration_no_overlap(self):
        """Test overlap calculation for non-overlapping segments."""
        seg1_start, seg1_end = 1.0, 2.0
        seg2_start, seg2_end = 3.0, 4.0

        overlap = calculate_overlap_duration(seg1_start, seg1_end, seg2_start, seg2_end)

        assert overlap == 0.0

    def test_calculate_overlap_duration_adjacent(self):
        """Test overlap calculation for adjacent segments."""
        seg1_start, seg1_end = 1.0, 2.0
        seg2_start, seg2_end = 2.0, 3.0

        overlap = calculate_overlap_duration(seg1_start, seg1_end, seg2_start, seg2_end)

        # Adjacent but not overlapping
        assert overlap == 0.0

    def test_empty_transcripts(self):
        """Test handling of empty transcript list."""
        transcripts = []
        speakers = [
            SpeakerSegment(start=0.0, end=5.0, speaker_id="speaker_0")
        ]

        aligned = align_transcript_with_speakers(transcripts, speakers)

        assert aligned == []

    def test_empty_speakers(self):
        """Test handling of empty speaker list."""
        transcripts = [
            TranscriptSegment(start=1.0, end=2.0, text="Text", confidence=0.9)
        ]
        speakers = []

        aligned = align_transcript_with_speakers(transcripts, speakers)

        assert len(aligned) == 1
        assert aligned[0].speaker_id == "unknown"

    def test_speaker_switch_mid_sentence(self):
        """Test handling of speaker switch during a single transcript segment."""
        # Long transcript
        transcript = [
            TranscriptSegment(start=1.0, end=4.0, text="Long sentence", confidence=0.88)
        ]

        # Speaker switch at 2.5s (40% speaker_0, 60% speaker_1)
        speakers = [
            SpeakerSegment(start=0.0, end=2.5, speaker_id="speaker_0"),  # 1.5s overlap
            SpeakerSegment(start=2.5, end=5.0, speaker_id="speaker_1"),  # 1.5s overlap (tie)
        ]

        aligned = align_transcript_with_speakers(transcript, speakers)

        # In case of tie, should choose first speaker
        assert len(aligned) == 1
        # Speaker_0 has 1.5s (1.0-2.5), speaker_1 has 1.5s (2.5-4.0)
        # Implementation should handle ties consistently

    def test_confidence_preservation(self):
        """Test that confidence scores are preserved through alignment."""
        transcripts = [
            TranscriptSegment(start=1.0, end=2.0, text="High conf", confidence=0.99),
            TranscriptSegment(start=2.0, end=3.0, text="Low conf", confidence=0.45),
        ]

        speakers = [
            SpeakerSegment(start=0.0, end=5.0, speaker_id="speaker_0")
        ]

        aligned = align_transcript_with_speakers(transcripts, speakers)

        assert aligned[0].confidence == 0.99
        assert aligned[1].confidence == 0.45

    def test_overlap_threshold_sensitivity(self):
        """Test that overlap_threshold parameter affects flagging."""
        transcript = [
            TranscriptSegment(start=1.0, end=3.0, text="Text", confidence=0.9)
        ]

        # 50/50 split between two speakers
        speakers = [
            SpeakerSegment(start=0.0, end=2.0, speaker_id="speaker_0"),  # 1s overlap
            SpeakerSegment(start=2.0, end=4.0, speaker_id="speaker_1"),  # 1s overlap
        ]

        # Strict threshold (high) - should not flag as overlap
        aligned_strict = align_transcript_with_speakers(
            transcript, speakers, overlap_threshold=0.8
        )
        assert aligned_strict[0].is_overlap is False

        # Lenient threshold (low) - should flag as overlap
        aligned_lenient = align_transcript_with_speakers(
            transcript, speakers, overlap_threshold=0.3
        )
        assert aligned_lenient[0].is_overlap is True

    def test_aligned_segment_to_dict(self):
        """Test JSON serialization of aligned segments."""
        transcript = [
            TranscriptSegment(start=1.0, end=2.0, text="Test", confidence=0.9)
        ]
        speakers = [
            SpeakerSegment(start=0.0, end=3.0, speaker_id="speaker_0")
        ]

        aligned = align_transcript_with_speakers(transcript, speakers)

        json_dict = aligned[0].to_dict()

        assert json_dict["start"] == 1.0
        assert json_dict["end"] == 2.0
        assert json_dict["text"] == "Test"
        assert json_dict["speaker_id"] == "speaker_0"
        assert json_dict["confidence"] == 0.9
        assert json_dict["is_overlap"] is False
        assert json_dict["duration"] == 1.0
