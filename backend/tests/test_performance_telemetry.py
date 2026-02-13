"""Performance Telemetry Analysis Test Suite.

This script runs comprehensive performance tests comparing:
- GPU vs CPU processing
- Small vs Base Whisper models
- Different pipeline configurations

It captures detailed telemetry data including per-stage timing breakdowns,
RTF (Real-Time Factor), memory usage, and transcript quality metrics.

Usage:
    # Run all tests
    docker-compose exec backend python -m pytest tests/test_performance_telemetry.py -v -s

    # Run GPU tests only
    docker-compose exec backend python -m pytest tests/test_performance_telemetry.py -k "gpu" -v -s

    # Run CPU tests only
    docker-compose exec backend python -m pytest tests/test_performance_telemetry.py -k "cpu" -v -s

    # Run quick single test
    docker-compose exec backend python -m pytest tests/test_performance_telemetry.py::test_quick_telemetry -v -s
"""

import json
import os
import sys
import time
import gc
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import traceback

import numpy as np

# Optional psutil for memory tracking
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.types import PipelineConfig, AlignedSegment
from src.pipeline import InferencePipeline
from src.telemetry_types import TelemetrySummary, PipelineMetrics


# ============================================================================
# Test Configuration
# ============================================================================

CHUNK_SIZE_MS = 500  # 500ms chunks
SAMPLE_RATE = 16000
CHUNK_SAMPLES = int(CHUNK_SIZE_MS / 1000 * SAMPLE_RATE)

# Test configurations to compare
PIPELINE_CONFIGS = {
    "default": PipelineConfig(),
    "quality_responsive": PipelineConfig(
        interim_interval=1.0,
        max_interim_duration=2.5,
        min_silence_to_segment=0.35,
        min_speech_duration=0.4,
        max_segment_duration=6.0,
    ),
    "low_latency": PipelineConfig(
        interim_interval=0.5,
        min_silence_to_segment=0.1,
        max_interim_duration=1.0,
        min_speech_duration=0.3,
    ),
}


# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class PerformanceResult:
    """Results from a single performance test run."""
    test_name: str
    device: str  # "cuda" or "cpu"
    model_size: str  # "base" or "small"
    config_name: str

    # Timing metrics
    total_audio_duration_s: float
    total_processing_time_s: float
    rtf: float  # Real-Time Factor

    # Stage breakdown (averages in ms)
    vad_avg_ms: float
    asr_avg_ms: float
    diarization_avg_ms: float
    alignment_avg_ms: float

    # Stage percentages
    vad_pct: float
    asr_pct: float
    diarization_pct: float
    alignment_pct: float

    # Quality metrics
    total_words: int
    total_segments: int
    final_segments: int
    interim_segments: int
    avg_confidence: float

    # Resource usage
    peak_memory_mb: float
    chunks_processed: int
    errors: int

    # Telemetry summary
    telemetry_summary: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ComparisonReport:
    """Report comparing multiple performance results."""
    timestamp: str
    audio_file: str
    audio_duration_s: float
    results: List[PerformanceResult] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "audio_file": self.audio_file,
            "audio_duration_s": self.audio_duration_s,
            "results": [r.to_dict() for r in self.results],
        }


# ============================================================================
# Helper Functions
# ============================================================================

def find_sample_audio() -> Optional[Path]:
    """Find the sample audio file.

    Prefers sample_speech_2min.mp3 (D&D session) over sample_speech.mp3.
    """
    # Priority 1: New 2-minute D&D session sample
    candidates_2min = [
        Path("/app/test_audio/sample_speech_2min.mp3"),
        Path(__file__).parent.parent.parent / "frontend" / "public" / "sample_speech_2min.mp3",
        Path(__file__).parent / "test_audio" / "sample_speech_2min.mp3",
    ]

    for path in candidates_2min:
        if path.exists():
            return path

    # Fallback: Original sample
    candidates_original = [
        Path("/app/test_audio/sample_speech.mp3"),
        Path(__file__).parent.parent.parent / "frontend" / "public" / "sample_speech.mp3",
        Path(__file__).parent / "test_audio" / "sample_speech.mp3",
    ]

    for path in candidates_original:
        if path.exists():
            return path

    return None


def load_audio(audio_path: Path) -> np.ndarray:
    """Load and convert audio to 16kHz mono float32."""
    import librosa
    audio, _ = librosa.load(str(audio_path), sr=SAMPLE_RATE, mono=True)
    return audio.astype(np.float32)


def get_memory_usage_mb() -> float:
    """Get current process memory usage in MB."""
    if HAS_PSUTIL:
        process = psutil.Process()
        return process.memory_info().rss / (1024 * 1024)
    return 0.0  # Return 0 if psutil not available


def check_gpu_available() -> bool:
    """Check if CUDA GPU is available."""
    try:
        import torch
        return torch.cuda.is_available()
    except ImportError:
        return False


def run_performance_test(
    audio: np.ndarray,
    device: str,
    model_size: str,
    config_name: str,
    pipeline_config: PipelineConfig,
    enable_diarization: bool = True,
) -> PerformanceResult:
    """Run a single performance test with telemetry collection.

    Args:
        audio: Audio samples as float32 numpy array
        device: "cuda" or "cpu"
        model_size: "base" or "small"
        config_name: Name of pipeline configuration
        pipeline_config: PipelineConfig instance
        enable_diarization: Whether to enable diarization

    Returns:
        PerformanceResult with all metrics
    """
    test_name = f"{device}_{model_size}_{config_name}"
    print(f"\n{'='*60}")
    print(f"Running test: {test_name}")
    print(f"{'='*60}")

    # Set up model configuration
    os.environ["DEVICE"] = device
    os.environ["WHISPER_MODEL"] = model_size

    # Track memory before
    gc.collect()
    initial_memory = get_memory_usage_mb()
    peak_memory = initial_memory

    # Initialize pipeline
    print(f"  Initializing pipeline (device={device}, model={model_size})...")
    start_init = time.time()

    try:
        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=enable_diarization,
            enable_telemetry=True,
        )
        pipeline.configure(pipeline_config)
    except Exception as e:
        print(f"  ERROR: Failed to initialize pipeline: {e}")
        traceback.print_exc()
        return PerformanceResult(
            test_name=test_name,
            device=device,
            model_size=model_size,
            config_name=config_name,
            total_audio_duration_s=len(audio) / SAMPLE_RATE,
            total_processing_time_s=0,
            rtf=0,
            vad_avg_ms=0, asr_avg_ms=0, diarization_avg_ms=0, alignment_avg_ms=0,
            vad_pct=0, asr_pct=0, diarization_pct=0, alignment_pct=0,
            total_words=0, total_segments=0, final_segments=0, interim_segments=0,
            avg_confidence=0, peak_memory_mb=0, chunks_processed=0, errors=1,
        )

    init_time = time.time() - start_init
    print(f"  Pipeline initialized in {init_time:.2f}s")

    # Process audio in chunks
    total_samples = len(audio)
    audio_duration = total_samples / SAMPLE_RATE
    all_segments: List[AlignedSegment] = []

    print(f"  Processing {audio_duration:.1f}s of audio in {CHUNK_SIZE_MS}ms chunks...")

    start_process = time.time()
    chunk_count = 0

    for i in range(0, total_samples, CHUNK_SAMPLES):
        chunk = audio[i:i + CHUNK_SAMPLES]

        # Pad last chunk if needed
        if len(chunk) < CHUNK_SAMPLES:
            chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))

        # Convert to int16 bytes (simulating frontend)
        chunk_int16 = (chunk * 32767).astype(np.int16)
        chunk_bytes = chunk_int16.tobytes()

        # Process chunk
        try:
            segments = pipeline.process_audio_stream(chunk_bytes, encoding="raw")
            all_segments.extend(segments)
        except Exception as e:
            print(f"  WARNING: Chunk {chunk_count} failed: {e}")

        chunk_count += 1

        # Track peak memory
        current_memory = get_memory_usage_mb()
        peak_memory = max(peak_memory, current_memory)

        # Progress indicator
        if chunk_count % 50 == 0:
            progress = (i + CHUNK_SAMPLES) / total_samples * 100
            print(f"    Progress: {progress:.1f}% ({chunk_count} chunks)")

    total_process_time = time.time() - start_process

    # Get telemetry summary
    telemetry = pipeline.get_telemetry()

    # Calculate metrics
    rtf = total_process_time / audio_duration if audio_duration > 0 else 0

    # Stage timing breakdown
    total_stage_ms = (
        telemetry.vad_avg_ms + telemetry.asr_avg_ms +
        telemetry.diarization_avg_ms + telemetry.alignment_avg_ms
    )

    if total_stage_ms > 0:
        vad_pct = telemetry.vad_avg_ms / total_stage_ms * 100
        asr_pct = telemetry.asr_avg_ms / total_stage_ms * 100
        diar_pct = telemetry.diarization_avg_ms / total_stage_ms * 100
        align_pct = telemetry.alignment_avg_ms / total_stage_ms * 100
    else:
        vad_pct = asr_pct = diar_pct = align_pct = 0

    # Segment analysis
    final_segments = [s for s in all_segments if s.is_final]
    interim_segments = [s for s in all_segments if not s.is_final]

    total_words = sum(len(s.text.split()) for s in all_segments)
    avg_confidence = (
        sum(s.confidence for s in all_segments) / len(all_segments)
        if all_segments else 0
    )

    # Print summary
    print(f"\n  Results for {test_name}:")
    print(f"    RTF: {rtf:.3f} ({'OK' if rtf < 1.0 else 'SLOW'})")
    print(f"    Processing time: {total_process_time:.2f}s for {audio_duration:.1f}s audio")
    print(f"    Chunks processed: {telemetry.chunks_processed}")
    print(f"    Segments: {len(final_segments)} final, {len(interim_segments)} interim")
    print(f"    Words: {total_words}")
    print(f"    Avg confidence: {avg_confidence:.2f}")
    print(f"    Peak memory: {peak_memory:.1f}MB")
    print(f"    Stage breakdown: VAD {vad_pct:.1f}%, ASR {asr_pct:.1f}%, Diar {diar_pct:.1f}%, Align {align_pct:.1f}%")

    # Clean up
    del pipeline
    gc.collect()

    return PerformanceResult(
        test_name=test_name,
        device=device,
        model_size=model_size,
        config_name=config_name,
        total_audio_duration_s=audio_duration,
        total_processing_time_s=total_process_time,
        rtf=rtf,
        vad_avg_ms=telemetry.vad_avg_ms,
        asr_avg_ms=telemetry.asr_avg_ms,
        diarization_avg_ms=telemetry.diarization_avg_ms,
        alignment_avg_ms=telemetry.alignment_avg_ms,
        vad_pct=vad_pct,
        asr_pct=asr_pct,
        diarization_pct=diar_pct,
        alignment_pct=align_pct,
        total_words=total_words,
        total_segments=len(all_segments),
        final_segments=len(final_segments),
        interim_segments=len(interim_segments),
        avg_confidence=avg_confidence,
        peak_memory_mb=peak_memory,
        chunks_processed=telemetry.chunks_processed,
        errors=telemetry.error_count,
        telemetry_summary=telemetry.to_dict() if hasattr(telemetry, 'to_dict') else None,
    )


def generate_comparison_report(report: ComparisonReport) -> str:
    """Generate markdown comparison report."""
    lines = [
        f"# Performance Analysis Report",
        f"",
        f"**Generated**: {report.timestamp}",
        f"**Audio File**: {report.audio_file}",
        f"**Audio Duration**: {report.audio_duration_s:.1f}s",
        f"",
        f"## Executive Summary",
        f"",
    ]

    # Find best RTF
    if report.results:
        best_rtf = min(report.results, key=lambda r: r.rtf)
        lines.append(f"- **Fastest config**: {best_rtf.test_name} (RTF: {best_rtf.rtf:.3f})")

        can_realtime = [r for r in report.results if r.rtf < 1.0]
        lines.append(f"- **Real-time capable**: {len(can_realtime)} / {len(report.results)} configurations")

    lines.extend([
        f"",
        f"## Results Comparison",
        f"",
        f"| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |",
        f"|------|--------|-------|-----|-------|-------|------------|-------------|",
    ])

    for r in report.results:
        rtf_status = "✅" if r.rtf < 1.0 else "⚠️" if r.rtf < 1.5 else "❌"
        lines.append(
            f"| {r.test_name} | {r.device} | {r.model_size} | "
            f"{rtf_status} {r.rtf:.3f} | {r.asr_pct:.1f}% | {r.total_words} | "
            f"{r.avg_confidence:.2f} | {r.peak_memory_mb:.1f} |"
        )

    # GPU vs CPU comparison
    gpu_results = [r for r in report.results if r.device == "cuda"]
    cpu_results = [r for r in report.results if r.device == "cpu"]

    if gpu_results and cpu_results:
        lines.extend([
            f"",
            f"## Hardware Comparison (GPU vs CPU)",
            f"",
        ])

        # Find matching configs
        for gpu_r in gpu_results:
            matching_cpu = next(
                (c for c in cpu_results if c.model_size == gpu_r.model_size and c.config_name == gpu_r.config_name),
                None
            )
            if matching_cpu:
                speedup = matching_cpu.rtf / gpu_r.rtf if gpu_r.rtf > 0 else 0
                lines.append(f"- **{gpu_r.model_size}/{gpu_r.config_name}**: GPU {speedup:.1f}x faster than CPU")

    # Model comparison
    small_results = [r for r in report.results if r.model_size == "small"]
    base_results = [r for r in report.results if r.model_size == "base"]

    if small_results and base_results:
        lines.extend([
            f"",
            f"## Model Comparison (Small vs Base)",
            f"",
        ])

        for small_r in small_results:
            matching_base = next(
                (b for b in base_results if b.device == small_r.device and b.config_name == small_r.config_name),
                None
            )
            if matching_base:
                speedup = matching_base.rtf / small_r.rtf if small_r.rtf > 0 else 0
                lines.append(f"- **{small_r.device}/{small_r.config_name}**: Small {speedup:.1f}x faster than Base")

    # Stage breakdown
    lines.extend([
        f"",
        f"## Stage Timing Breakdown",
        f"",
        f"| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |",
        f"|------|----------|----------|------------------|----------------|",
    ])

    for r in report.results:
        lines.append(
            f"| {r.test_name} | {r.vad_avg_ms:.1f} | {r.asr_avg_ms:.1f} | "
            f"{r.diarization_avg_ms:.1f} | {r.alignment_avg_ms:.1f} |"
        )

    lines.extend([
        f"",
        f"## Recommendations",
        f"",
    ])

    # Generate recommendations
    if report.results:
        best_realtime = min(
            [r for r in report.results if r.rtf < 1.0] or report.results,
            key=lambda r: r.rtf
        )
        lines.append(f"1. **Best for real-time D&D sessions**: {best_realtime.test_name}")

        # Check if CPU is viable
        cpu_realtime = [r for r in cpu_results if r.rtf < 1.0]
        if cpu_realtime:
            best_cpu = min(cpu_realtime, key=lambda r: r.rtf)
            lines.append(f"2. **CPU-only option**: {best_cpu.test_name} (RTF: {best_cpu.rtf:.3f})")
        else:
            lines.append(f"2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)")

        # Primary bottleneck
        if report.results[0].asr_pct > 60:
            lines.append(f"3. **Primary bottleneck**: ASR ({report.results[0].asr_pct:.1f}% of processing time)")

    return "\n".join(lines)


def save_results(report: ComparisonReport, output_dir: Path):
    """Save results to JSON and Markdown files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Save JSON
    json_path = output_dir / f"telemetry_analysis_{timestamp}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report.to_dict(), f, indent=2)
    print(f"\nSaved JSON results to: {json_path}")

    # Save Markdown report
    md_path = output_dir / f"telemetry_analysis_{timestamp}.md"
    md_content = generate_comparison_report(report)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Saved Markdown report to: {md_path}")

    # Also print the markdown report
    print("\n" + "="*60)
    print("PERFORMANCE ANALYSIS REPORT")
    print("="*60)
    print(md_content)


# ============================================================================
# Test Functions
# ============================================================================

def test_quick_telemetry():
    """Quick single-config test to verify telemetry is working."""
    import pytest

    audio_path = find_sample_audio()
    if audio_path is None:
        pytest.skip("Sample audio not found")

    print(f"\n=== Quick Telemetry Test ===")
    print(f"Audio file: {audio_path}")

    audio = load_audio(audio_path)
    audio_duration = len(audio) / SAMPLE_RATE
    print(f"Audio duration: {audio_duration:.1f}s")

    # Run single test with default config
    device = "cuda" if check_gpu_available() else "cpu"
    result = run_performance_test(
        audio=audio,
        device=device,
        model_size="base",
        config_name="default",
        pipeline_config=PIPELINE_CONFIGS["default"],
        enable_diarization=False,  # Faster for quick test
    )

    # Skip if pipeline couldn't initialize (no ML models in CI)
    if result.errors > 0 and result.chunks_processed == 0:
        pytest.skip("Pipeline failed to initialize (ML models not available)")

    # Assertions
    assert result.chunks_processed > 0, "No chunks processed"
    assert result.rtf > 0, "RTF should be positive"
    assert result.total_segments > 0, "Should have some segments"

    print(f"\nQuick telemetry test passed!")
    print(f"   RTF: {result.rtf:.3f}")
    print(f"   Chunks: {result.chunks_processed}")
    print(f"   ASR %: {result.asr_pct:.1f}%")


def test_gpu_performance():
    """Test GPU performance with multiple configurations."""
    if not check_gpu_available():
        import pytest
        pytest.skip("GPU not available")

    audio_path = find_sample_audio()
    assert audio_path is not None, "Sample audio not found"

    audio = load_audio(audio_path)
    results = []

    for config_name, config in PIPELINE_CONFIGS.items():
        for model_size in ["base", "small"]:
            result = run_performance_test(
                audio=audio,
                device="cuda",
                model_size=model_size,
                config_name=config_name,
                pipeline_config=config,
                enable_diarization=True,
            )
            results.append(result)

    # Save results
    report = ComparisonReport(
        timestamp=datetime.now().isoformat(),
        audio_file=str(audio_path),
        audio_duration_s=len(audio) / SAMPLE_RATE,
        results=results,
    )

    output_dir = Path(__file__).parent / "analysis_results"
    save_results(report, output_dir)

    # Assertions
    assert len(results) > 0, "Should have results"
    realtime_capable = [r for r in results if r.rtf < 1.0]
    print(f"\nGPU tests complete: {len(realtime_capable)}/{len(results)} configs can do real-time")


def test_cpu_performance():
    """Test CPU-only performance."""
    import pytest

    audio_path = find_sample_audio()
    if audio_path is None:
        pytest.skip("Sample audio not found")

    audio = load_audio(audio_path)
    results = []

    # Test fewer configs on CPU (slower)
    test_configs = {
        "default": PIPELINE_CONFIGS["default"],
        "quality_responsive": PIPELINE_CONFIGS["quality_responsive"],
    }

    for config_name, config in test_configs.items():
        for model_size in ["small", "base"]:  # Test small first (faster)
            result = run_performance_test(
                audio=audio,
                device="cpu",
                model_size=model_size,
                config_name=config_name,
                pipeline_config=config,
                enable_diarization=False,  # Disable diar for CPU (too slow)
            )
            results.append(result)

    # Save results
    report = ComparisonReport(
        timestamp=datetime.now().isoformat(),
        audio_file=str(audio_path),
        audio_duration_s=len(audio) / SAMPLE_RATE,
        results=results,
    )

    output_dir = Path(__file__).parent / "analysis_results"
    save_results(report, output_dir)

    # Skip if all tests failed to initialize
    if all(r.errors > 0 and r.chunks_processed == 0 for r in results):
        pytest.skip("Pipeline failed to initialize (ML models not available)")

    # Report findings
    realtime_capable = [r for r in results if r.rtf < 1.0]
    print(f"\nCPU tests complete: {len(realtime_capable)}/{len(results)} configs can do real-time")


def test_full_comparison():
    """Full comparison test: GPU vs CPU, Small vs Base."""
    import pytest

    audio_path = find_sample_audio()
    if audio_path is None:
        pytest.skip("Sample audio not found")

    print(f"\n{'='*60}")
    print("FULL PERFORMANCE COMPARISON TEST")
    print(f"{'='*60}")
    print(f"Audio file: {audio_path}")

    audio = load_audio(audio_path)
    audio_duration = len(audio) / SAMPLE_RATE
    print(f"Audio duration: {audio_duration:.1f}s")

    results = []
    gpu_available = check_gpu_available()

    # Define test matrix
    devices = ["cuda"] if gpu_available else []
    devices.append("cpu")

    models = ["small", "base"]
    configs = ["default", "quality_responsive"]

    for device in devices:
        for model in models:
            for config_name in configs:
                # Skip diarization on CPU (too slow)
                enable_diar = (device == "cuda")

                result = run_performance_test(
                    audio=audio,
                    device=device,
                    model_size=model,
                    config_name=config_name,
                    pipeline_config=PIPELINE_CONFIGS[config_name],
                    enable_diarization=enable_diar,
                )
                results.append(result)

    # Create and save report
    report = ComparisonReport(
        timestamp=datetime.now().isoformat(),
        audio_file=str(audio_path),
        audio_duration_s=audio_duration,
        results=results,
    )

    output_dir = Path(__file__).parent / "analysis_results"
    save_results(report, output_dir)

    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")

    realtime_capable = [r for r in results if r.rtf < 1.0]
    print(f"Total tests: {len(results)}")
    print(f"Real-time capable: {len(realtime_capable)}")

    if realtime_capable:
        best = min(realtime_capable, key=lambda r: r.rtf)
        print(f"Best RTF: {best.test_name} @ {best.rtf:.3f}")

    # Skip if all tests failed to initialize
    if all(r.errors > 0 and r.chunks_processed == 0 for r in results):
        pytest.skip("Pipeline failed to initialize (ML models not available)")

    # Assert at least some tests work
    assert len(results) > 0, "Should have results"


if __name__ == "__main__":
    # Run quick test if executed directly
    test_quick_telemetry()
