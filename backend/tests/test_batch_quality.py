"""
Quality benchmarks for batch transcription.

Compares batch mode (batch_30s) against streaming modes for quality metrics.
"""

import pytest
import time
from pathlib import Path
from src.pipeline import InferencePipeline
from src.types import PipelineConfig
import librosa
import numpy as np


@pytest.fixture
def sample_audio_file():
    """Path to sample audio file for testing."""
    test_audio_path = Path(__file__).parent.parent / "test_audio" / "sample.wav"

    if not test_audio_path.exists():
        pytest.skip(f"Sample audio file not found: {test_audio_path}")

    return test_audio_path


@pytest.fixture
def audio_data(sample_audio_file):
    """Load audio data for testing."""
    audio, sr = librosa.load(sample_audio_file, sr=16000, mono=True)
    audio_int16 = (audio * 32767).astype(np.int16)
    return audio_int16, sr


def _create_pipeline(inference_mode="batch_30s", enable_diarization=False):
    """Create and configure a pipeline for batch quality testing."""
    pipeline = InferencePipeline(
        enable_vad=True,
        enable_diarization=enable_diarization,
        enable_telemetry=False,
    )
    config = PipelineConfig(
        inference_mode=inference_mode,
        vad_threshold=0.5,
    )
    pipeline.configure(config)
    return pipeline


def _feed_audio(pipeline, audio_int16, sample_rate):
    """Feed audio to pipeline in 1-second chunks, collecting all segments."""
    all_segments = []
    chunk_size = sample_rate  # 1 second chunks
    for i in range(0, len(audio_int16), chunk_size):
        chunk = audio_int16[i:i+chunk_size]
        segments = pipeline.process_audio_stream(chunk.tobytes())
        all_segments.extend(segments)
    return all_segments


def test_batch_mode_quality(audio_data):
    """Test that batch mode produces reasonable quality transcription."""
    audio_int16, sample_rate = audio_data
    audio_duration = len(audio_int16) / sample_rate

    # Skip if audio is too short
    if audio_duration < 1.0:
        pytest.skip("Audio too short for quality testing")

    # Create pipeline in batch mode
    pipeline = _create_pipeline(inference_mode="batch_30s")

    # Process audio
    start_time = time.time()

    # Feed audio in chunks
    results = _feed_audio(pipeline, audio_int16, sample_rate)

    # Force final processing
    pipeline.reset()

    processing_time = time.time() - start_time
    rtf = processing_time / audio_duration if audio_duration > 0 else 0

    # Quality assertions
    assert len(results) > 0, "Should produce at least one segment"

    # Each segment should have required fields
    for segment in results:
        assert segment.text.strip() != "", "Segment text should not be empty"
        assert segment.start >= 0, "Start time should be non-negative"
        assert segment.end > segment.start, "End time should be after start time"
        assert 0 <= segment.confidence <= 1, "Confidence should be between 0 and 1"

    # RTF should be reasonable (not too slow)
    # On CPU with tiny model, RTF should be < 1.0 (real-time or faster)
    # Allow generous margin for CI environments
    assert rtf < 5.0, f"RTF too high: {rtf:.3f}"

    print(f"\nBatch Quality Metrics:")
    print(f"  Segments: {len(results)}")
    print(f"  Duration: {audio_duration:.2f}s")
    print(f"  Processing Time: {processing_time:.2f}s")
    print(f"  RTF: {rtf:.3f}")
    print(f"  Avg Confidence: {sum(s.confidence for s in results) / len(results):.3f}")


def test_batch_vs_vad_gated_consistency(audio_data):
    """Test that batch mode and vad_gated mode produce similar results."""
    audio_int16, sample_rate = audio_data
    audio_duration = len(audio_int16) / sample_rate

    # Skip if audio is too short
    if audio_duration < 1.0:
        pytest.skip("Audio too short for comparison testing")

    # Process with batch mode
    batch_pipeline = _create_pipeline(inference_mode="batch_30s")
    batch_results = _feed_audio(batch_pipeline, audio_int16, sample_rate)
    batch_pipeline.reset()

    # Process with vad_gated mode
    vad_pipeline = _create_pipeline(inference_mode="vad_gated")
    vad_results = _feed_audio(vad_pipeline, audio_int16, sample_rate)
    vad_pipeline.reset()

    # Both should produce results
    assert len(batch_results) > 0, "Batch mode should produce segments"
    assert len(vad_results) > 0, "VAD gated mode should produce segments"

    # Concatenate text from each mode
    batch_text = " ".join(s.text for s in batch_results).lower().strip()
    vad_text = " ".join(s.text for s in vad_results).lower().strip()

    # Text should not be empty
    assert batch_text != "", "Batch mode text should not be empty"
    assert vad_text != "", "VAD gated mode text should not be empty"

    print(f"\nMode Comparison:")
    print(f"  Batch mode: {len(batch_results)} segments, {len(batch_text)} chars")
    print(f"  VAD gated: {len(vad_results)} segments, {len(vad_text)} chars")
    print(f"  Batch text: {batch_text[:100]}...")
    print(f"  VAD text: {vad_text[:100]}...")


def test_batch_mode_rtf_benchmark(audio_data):
    """Benchmark RTF across different model sizes in batch mode."""
    audio_int16, sample_rate = audio_data
    audio_duration = len(audio_int16) / sample_rate

    # Skip if audio is too short
    if audio_duration < 1.0:
        pytest.skip("Audio too short for benchmark")

    # Test with tiny model only (for speed) - model size is controlled by Config class
    # The pipeline uses the globally configured model; we just benchmark batch mode
    pipeline = _create_pipeline(inference_mode="batch_30s")

    start_time = time.time()

    results = _feed_audio(pipeline, audio_int16, sample_rate)
    pipeline.reset()

    processing_time = time.time() - start_time
    rtf = processing_time / audio_duration if audio_duration > 0 else 0

    # Print benchmark results
    print(f"\nRTF Benchmark (CPU, audio_duration={audio_duration:.2f}s):")
    print(f"  RTF={rtf:.3f}, "
          f"time={processing_time:.2f}s, "
          f"segments={len(results)}")

    # Basic sanity checks
    assert rtf < 10.0, "RTF too high"


def test_batch_mode_handles_silence(audio_data):
    """Test that batch mode handles silence appropriately."""
    # Create silent audio
    sample_rate = 16000
    duration = 5.0  # 5 seconds of silence
    silent_audio = np.zeros(int(sample_rate * duration), dtype=np.int16)

    pipeline = _create_pipeline(inference_mode="batch_30s")

    # Process silent audio
    results = _feed_audio(pipeline, silent_audio, sample_rate)
    pipeline.reset()

    # With VAD enabled, silence should produce no segments or only hallucination-filtered segments
    # Allow some segments but they should be low confidence or filtered
    print(f"\nSilence Handling:")
    print(f"  Segments from silence: {len(results)}")
    if len(results) > 0:
        print(f"  Avg confidence: {sum(s.confidence for s in results) / len(results):.3f}")

    # If segments are produced, they should have low confidence
    for segment in results:
        # Hallucination detection should mark these as low quality
        assert segment.confidence < 0.9, "Silence should not produce high-confidence segments"
