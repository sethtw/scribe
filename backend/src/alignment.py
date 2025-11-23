"""Temporal alignment of transcription and speaker diarization.

This module aligns transcript segments (from ASR) with speaker segments
(from diarization) using temporal overlap and voting mechanisms.
"""

import logging
from typing import List, Dict
from collections import defaultdict

from src.types import TranscriptSegment, SpeakerSegment, AlignedSegment

logger = logging.getLogger(__name__)


def calculate_overlap_duration(
    seg1_start: float,
    seg1_end: float,
    seg2_start: float,
    seg2_end: float,
) -> float:
    """Calculate temporal overlap duration between two segments.

    Args:
        seg1_start: Start time of first segment
        seg1_end: End time of first segment
        seg2_start: Start time of second segment
        seg2_end: End time of second segment

    Returns:
        Overlap duration in seconds (0.0 if no overlap)
    """
    # Find the overlapping region
    overlap_start = max(seg1_start, seg2_start)
    overlap_end = min(seg1_end, seg2_end)

    # If start >= end, there's no overlap
    if overlap_start >= overlap_end:
        return 0.0

    return overlap_end - overlap_start


def align_transcript_with_speakers(
    transcripts: List[TranscriptSegment],
    speakers: List[SpeakerSegment],
    overlap_threshold: float = 0.3,
) -> List[AlignedSegment]:
    """Align transcript segments with speaker segments using voting.

    For each transcript segment, calculates the overlap duration with each
    speaker segment and assigns the transcript to the speaker with maximum
    overlap (voting mechanism).

    Args:
        transcripts: List of transcript segments from ASR
        speakers: List of speaker segments from diarization
        overlap_threshold: Minimum overlap ratio to flag as multi-speaker
            (e.g., 0.3 means if >30% overlaps with multiple speakers, flag)

    Returns:
        List of AlignedSegment with speaker assignments
    """
    if not transcripts:
        logger.debug("No transcripts to align")
        return []

    if not speakers:
        logger.warning("No speaker segments provided. Assigning all to 'unknown'")
        return [
            AlignedSegment(
                start=t.start,
                end=t.end,
                text=t.text,
                speaker_id="unknown",
                confidence=t.confidence,
                is_overlap=False,
            )
            for t in transcripts
        ]

    aligned_segments = []

    for transcript in transcripts:
        # Calculate overlap with each speaker
        speaker_overlaps: Dict[str, float] = defaultdict(float)

        for speaker in speakers:
            overlap = calculate_overlap_duration(
                transcript.start,
                transcript.end,
                speaker.start,
                speaker.end,
            )

            if overlap > 0:
                speaker_overlaps[speaker.speaker_id] += overlap

        # Determine speaker assignment
        if not speaker_overlaps:
            # No overlap with any speaker
            assigned_speaker = "unknown"
            is_overlap = False
            logger.debug(
                f"Transcript [{transcript.start:.2f}-{transcript.end:.2f}] "
                f"has no speaker overlap"
            )
        else:
            # Find speaker with maximum overlap (voting)
            assigned_speaker = max(speaker_overlaps, key=speaker_overlaps.get)  # type: ignore
            max_overlap = speaker_overlaps[assigned_speaker]

            # Check if multiple speakers have significant overlap
            transcript_duration = transcript.end - transcript.start
            is_overlap = _detect_multi_speaker_overlap(
                speaker_overlaps, transcript_duration, overlap_threshold
            )

            if is_overlap:
                logger.debug(
                    f"Transcript [{transcript.start:.2f}-{transcript.end:.2f}] "
                    f"has overlapping speakers: {dict(speaker_overlaps)}"
                )

        # Create aligned segment
        aligned = AlignedSegment(
            start=transcript.start,
            end=transcript.end,
            text=transcript.text,
            speaker_id=assigned_speaker,
            confidence=transcript.confidence,
            is_overlap=is_overlap,
        )
        aligned_segments.append(aligned)

    logger.info(f"Aligned {len(aligned_segments)} segments")
    return aligned_segments


def _detect_multi_speaker_overlap(
    speaker_overlaps: Dict[str, float],
    transcript_duration: float,
    overlap_threshold: float,
) -> bool:
    """Detect if multiple speakers have significant overlap.

    Args:
        speaker_overlaps: Dict mapping speaker_id to overlap duration
        transcript_duration: Duration of the transcript segment
        overlap_threshold: Minimum ratio to consider as significant

    Returns:
        True if multiple speakers have significant overlap
    """
    if len(speaker_overlaps) < 2:
        return False

    # Sort speakers by overlap duration (descending)
    sorted_speakers = sorted(
        speaker_overlaps.items(), key=lambda x: x[1], reverse=True
    )

    # Get top two speakers
    first_overlap = sorted_speakers[0][1]
    second_overlap = sorted_speakers[1][1]

    # Calculate overlap ratios
    second_ratio = second_overlap / transcript_duration if transcript_duration > 0 else 0

    # If second speaker has > threshold ratio, flag as overlap
    return second_ratio > overlap_threshold


def merge_adjacent_segments(
    segments: List[AlignedSegment],
    max_gap: float = 0.5,
) -> List[AlignedSegment]:
    """Merge adjacent segments from the same speaker.

    Optional post-processing step to clean up fragmented output.

    Args:
        segments: List of aligned segments
        max_gap: Maximum gap in seconds to merge across

    Returns:
        List of merged segments
    """
    if not segments:
        return []

    # Sort by start time
    sorted_segments = sorted(segments, key=lambda s: s.start)

    merged = []
    current = None

    for seg in sorted_segments:
        if current is None:
            current = seg
            continue

        # Check if we can merge with current
        gap = seg.start - current.end
        same_speaker = seg.speaker_id == current.speaker_id
        not_overlap = not (current.is_overlap or seg.is_overlap)

        if same_speaker and not_overlap and gap <= max_gap:
            # Merge: extend current segment
            current = AlignedSegment(
                start=current.start,
                end=seg.end,
                text=f"{current.text} {seg.text}",
                speaker_id=current.speaker_id,
                confidence=min(current.confidence, seg.confidence),  # Take minimum
                is_overlap=False,
            )
        else:
            # Cannot merge: save current and start new
            merged.append(current)
            current = seg

    # Don't forget the last segment
    if current is not None:
        merged.append(current)

    logger.info(f"Merged {len(segments)} segments into {len(merged)}")
    return merged
