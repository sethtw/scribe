#!/usr/bin/env python3
"""
Test utility to process audio files and generate transcripts.

This simulates the streaming pipeline to diagnose deduplication issues.
Usage:
    python scripts/test_transcript_utility.py frontend/public/sample_speech.mp3

Output:
    - Prints transcript segments as they would appear in the UI
    - Compares with expected transcript if provided
"""

import argparse
import logging
import sys
from pathlib import Path

# Add backend to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import librosa
import numpy as np

from src.pipeline import InferencePipeline
from src.types import AlignedSegment

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def simulate_streaming(pipeline: InferencePipeline, audio_path: str, chunk_duration_ms: int = 500) -> list[AlignedSegment]:
    """
    Simulate streaming by sending audio in chunks.

    Args:
        pipeline: Initialized InferencePipeline
        audio_path: Path to audio file
        chunk_duration_ms: Chunk size in milliseconds (simulates WebSocket chunks)

    Returns:
        List of all aligned segments produced
    """
    # Load audio file
    logger.info(f"Loading audio: {audio_path}")
    audio, sr = librosa.load(audio_path, sr=16000, mono=True)

    # Convert to 16-bit PCM bytes (what the frontend sends)
    audio_int16 = (audio * 32767).astype(np.int16)
    audio_bytes = audio_int16.tobytes()

    # Calculate chunk size in bytes (16kHz, 16-bit = 32000 bytes/sec)
    chunk_bytes = int(16000 * 2 * chunk_duration_ms / 1000)

    logger.info(f"Audio duration: {len(audio)/16000:.2f}s")
    logger.info(f"Chunk size: {chunk_duration_ms}ms ({chunk_bytes} bytes)")
    logger.info(f"Total chunks: {len(audio_bytes) // chunk_bytes}")

    all_segments: list[AlignedSegment] = []

    # Process in chunks (simulating WebSocket streaming)
    for i in range(0, len(audio_bytes), chunk_bytes):
        chunk = audio_bytes[i:i + chunk_bytes]

        if not chunk:
            continue

        # Send chunk to pipeline
        segments = pipeline.process_audio_stream(chunk, encoding="raw")

        if segments:
            logger.info(f"Chunk {i//chunk_bytes}: Got {len(segments)} segments")
            for seg in segments:
                logger.info(f"  [{seg.start:.2f}-{seg.end:.2f}] {seg.speaker_id}: {seg.text[:60]}...")
            all_segments.extend(segments)

    # Flush remaining buffer by sending silence to trigger end-of-speech
    # The VAD-gated approach needs silence after speech to trigger transcription
    logger.info("Flushing buffer with silence...")
    silence_samples = np.zeros(16000, dtype=np.int16)  # 1 second of silence
    silence_bytes = silence_samples.tobytes()

    # Send multiple silence chunks to exceed min_silence_to_segment
    for i in range(3):
        final_segments = pipeline.process_audio_stream(silence_bytes, encoding="raw")
        if final_segments:
            logger.info(f"Flush {i}: Got {len(final_segments)} segments")
            for seg in final_segments:
                logger.info(f"  [{seg.start:.2f}-{seg.end:.2f}] {seg.speaker_id}: {seg.text[:60]}...")
            all_segments.extend(final_segments)

    return all_segments


def generate_transcript_text(segments: list[AlignedSegment]) -> str:
    """
    Generate transcript text from segments (like TranscriptViewer).

    Args:
        segments: List of aligned segments

    Returns:
        Combined transcript text
    """
    return " ".join(seg.text for seg in segments)


def compare_transcripts(actual: str, expected: str) -> dict:
    """
    Compare actual vs expected transcript.

    Returns:
        Dictionary with comparison metrics
    """
    actual_words = actual.lower().split()
    expected_words = expected.lower().split()

    # Simple word-level comparison
    actual_set = set(actual_words)
    expected_set = set(expected_words)

    common = actual_set & expected_set
    only_actual = actual_set - expected_set
    only_expected = expected_set - actual_set

    # Check for repeated words (sign of deduplication failure)
    word_counts = {}
    for word in actual_words:
        word_counts[word] = word_counts.get(word, 0) + 1

    repeated_words = {w: c for w, c in word_counts.items() if c > 2 and len(w) > 3}

    return {
        "actual_word_count": len(actual_words),
        "expected_word_count": len(expected_words),
        "common_words": len(common),
        "only_in_actual": len(only_actual),
        "only_in_expected": len(only_expected),
        "repeated_words": repeated_words,
        "duplication_ratio": len(actual_words) / max(len(expected_words), 1),
    }


def main():
    parser = argparse.ArgumentParser(description="Test audio transcription pipeline")
    parser.add_argument("audio_path", help="Path to audio file")
    parser.add_argument("--expected", "-e", help="Path to expected transcript file")
    parser.add_argument("--output", "-o", help="Output file for generated transcript")
    parser.add_argument("--chunk-ms", type=int, default=500, help="Chunk duration in ms")
    parser.add_argument("--file-mode", action="store_true", help="Use file processing mode (not streaming)")
    args = parser.parse_args()

    audio_path = Path(args.audio_path)
    if not audio_path.exists():
        logger.error(f"Audio file not found: {audio_path}")
        sys.exit(1)

    # Initialize pipeline
    logger.info("Initializing pipeline...")
    pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)

    if args.file_mode:
        # Use file-based processing (no streaming simulation)
        logger.info("Using file-based processing mode")
        segments = pipeline.process_audio_file(str(audio_path))
    else:
        # Simulate streaming
        logger.info("Using streaming simulation mode")
        segments = simulate_streaming(pipeline, str(audio_path), args.chunk_ms)

    # Generate transcript text
    transcript = generate_transcript_text(segments)

    print("\n" + "="*80)
    print("GENERATED TRANSCRIPT:")
    print("="*80)
    print(transcript)
    print("="*80 + "\n")

    # Save output if requested
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(transcript)
        logger.info(f"Transcript saved to: {output_path}")

    # Compare with expected if provided
    if args.expected:
        expected_path = Path(args.expected)
        if expected_path.exists():
            expected = expected_path.read_text().strip()

            print("\n" + "="*80)
            print("EXPECTED TRANSCRIPT:")
            print("="*80)
            print(expected)
            print("="*80 + "\n")

            comparison = compare_transcripts(transcript, expected)

            print("\n" + "="*80)
            print("COMPARISON METRICS:")
            print("="*80)
            print(f"Actual word count:   {comparison['actual_word_count']}")
            print(f"Expected word count: {comparison['expected_word_count']}")
            print(f"Duplication ratio:   {comparison['duplication_ratio']:.2f}x")
            print(f"Common words:        {comparison['common_words']}")
            print(f"Only in actual:      {comparison['only_in_actual']}")
            print(f"Only in expected:    {comparison['only_in_expected']}")

            if comparison['repeated_words']:
                print(f"\nRepeated words (>2 times, sign of dedup failure):")
                for word, count in sorted(comparison['repeated_words'].items(), key=lambda x: -x[1])[:20]:
                    print(f"  '{word}': {count}x")

            print("="*80 + "\n")
        else:
            logger.warning(f"Expected transcript not found: {expected_path}")

    # Print summary
    print(f"\nTotal segments: {len(segments)}")
    print(f"Total words: {len(transcript.split())}")

    return segments


if __name__ == "__main__":
    main()
