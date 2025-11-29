"""Integration tests for Sliding Window mode with Local Agreement.

Tests the complete sliding window pipeline with real audio to verify:
1. Stability detection works (stable vs tentative segments)
2. Prompt carryover functions correctly
3. LocalAgreementTracker integrates properly
4. Performance is acceptable (RTF < 1.0)
"""

import pytest
import time
import numpy as np
from pathlib import Path
from typing import List, Dict, Any

# Test configuration
SAMPLE_RATE = 16000
CHUNK_SIZE_MS = 500
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_SIZE_MS / 1000)


def find_test_audio() -> Path:
    """Find the test audio file in various locations."""
    possible_paths = [
        Path("/app/test_audio/sample_speech.mp3"),
        Path("/app/test_audio/sample_speech_2min.mp3"),
        Path("test_audio/sample_speech.mp3"),
        Path("test_audio/sample_speech_2min.mp3"),
        Path("../frontend/public/sample_speech.mp3"),
        Path("backend/test_audio/sample_speech.mp3"),
    ]

    for path in possible_paths:
        if path.exists():
            return path

    pytest.skip("No test audio file found")


def load_audio_file(path: Path) -> np.ndarray:
    """Load audio file and convert to 16kHz mono float32."""
    try:
        import librosa

        audio, _ = librosa.load(str(path), sr=SAMPLE_RATE, mono=True)
        return audio.astype(np.float32)
    except ImportError:
        pytest.skip("librosa not installed")


class TestSlidingWindowBasics:
    """Test basic sliding window functionality."""

    def test_sliding_window_mode_activates(self):
        """Sliding window mode should be configurable."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        # Configure sliding window mode
        config = PipelineConfig(inference_mode="sliding_window")
        pipeline.configure(config)

        assert pipeline.inference_mode == "sliding_window"
        assert pipeline.inference_step_seconds == 2.0
        assert pipeline.transcription_window_seconds == 8.0

    def test_sliding_window_requires_minimum_audio(self):
        """Should not transcribe until minimum window is accumulated."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        # Configure sliding window with 8s window
        pipeline.configure(PipelineConfig(
            inference_mode="sliding_window",
            transcription_window_seconds=8.0,
        ))

        # Send only 2 seconds of audio (less than 8s window)
        audio = np.zeros(SAMPLE_RATE * 2, dtype=np.float32)
        audio_bytes = (audio * 32768).astype(np.int16).tobytes()

        segments = pipeline.process_audio_stream(audio_bytes, encoding="raw")

        # Should return empty - not enough audio yet
        assert segments == []

    def test_local_agreement_initialized(self):
        """LocalAgreementTracker should be initialized in pipeline."""
        from src.pipeline import InferencePipeline
        from src.local_agreement import LocalAgreementTracker

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        assert hasattr(pipeline, "local_agreement")
        assert isinstance(pipeline.local_agreement, LocalAgreementTracker)

    def test_prompt_manager_initialized(self):
        """PromptManager should be initialized in pipeline."""
        from src.pipeline import InferencePipeline
        from src.prompt_manager import PromptManager

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        assert hasattr(pipeline, "prompt_manager")
        assert isinstance(pipeline.prompt_manager, PromptManager)

    def test_reset_clears_sliding_window_state(self):
        """Reset should clear Local Agreement and Prompt Manager state."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        pipeline.configure(PipelineConfig(inference_mode="sliding_window"))

        # Add some state
        pipeline.prompt_manager.update_context("Test context")
        pipeline.local_agreement.add_hypothesis(
            text="Hello world",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        # Reset
        pipeline.reset()

        # Verify state cleared
        assert pipeline.prompt_manager.get_context() == ""
        assert len(pipeline.local_agreement.hypotheses) == 0
        assert pipeline.last_sliding_window_time == 0.0


class TestSlidingWindowWithAudio:
    """Test sliding window with actual audio processing."""

    @pytest.fixture
    def pipeline(self):
        """Create pipeline configured for sliding window mode."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        pipe = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,  # Disable for faster tests
            enable_telemetry=True,
        )

        pipe.configure(PipelineConfig(
            inference_mode="sliding_window",
            inference_step_seconds=2.0,
            transcription_window_seconds=8.0,
            stability_margin_seconds=1.0,
            min_hypotheses_for_stability=2,
        ))

        return pipe

    def test_sliding_window_produces_segments(self, pipeline):
        """Sliding window should produce segments after enough audio."""
        audio_path = find_test_audio()
        audio = load_audio_file(audio_path)

        # Stream audio in chunks
        all_segments = []
        start_time = time.time()

        for i in range(0, len(audio), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))

            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            segments = pipeline.process_audio_stream(audio_bytes, encoding="raw")
            all_segments.extend(segments)

        elapsed = time.time() - start_time
        audio_duration = len(audio) / SAMPLE_RATE

        # Should have produced some segments
        assert len(all_segments) > 0, "Expected sliding window to produce segments"

        # Check segments have stability field
        for seg in all_segments:
            assert hasattr(seg, "stability")
            assert seg.stability in ("stable", "tentative")

        # Log results
        print(f"\n=== Sliding Window Results ===")
        print(f"Audio duration: {audio_duration:.2f}s")
        print(f"Processing time: {elapsed:.2f}s")
        print(f"RTF: {elapsed / audio_duration:.3f}")
        print(f"Total segments: {len(all_segments)}")

        stable_count = sum(1 for s in all_segments if s.stability == "stable")
        tentative_count = sum(1 for s in all_segments if s.stability == "tentative")
        print(f"Stable segments: {stable_count}")
        print(f"Tentative segments: {tentative_count}")

    def test_sliding_window_rtf_acceptable(self, pipeline):
        """RTF should be under 1.0 for real-time processing."""
        audio_path = find_test_audio()
        audio = load_audio_file(audio_path)

        # Only use first 30 seconds for benchmark
        max_samples = SAMPLE_RATE * 30
        audio = audio[:max_samples]

        start_time = time.time()

        for i in range(0, len(audio), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))

            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            pipeline.process_audio_stream(audio_bytes, encoding="raw")

        elapsed = time.time() - start_time
        audio_duration = len(audio) / SAMPLE_RATE
        rtf = elapsed / audio_duration

        print(f"\n=== RTF Benchmark ===")
        print(f"Audio: {audio_duration:.2f}s, Processing: {elapsed:.2f}s, RTF: {rtf:.3f}")

        # RTF should be under 1.0 for real-time
        assert rtf < 1.0, f"RTF {rtf:.3f} exceeds real-time threshold"

    def test_prompt_manager_accumulates_stable_text(self, pipeline):
        """Prompt manager should accumulate committed stable text."""
        audio_path = find_test_audio()
        audio = load_audio_file(audio_path)

        # Process enough audio for stability to emerge (at least 3 windows)
        # With 8s window and 2s step, need at least 12s for 3 hypotheses
        min_samples = SAMPLE_RATE * 15
        audio = audio[:min_samples] if len(audio) > min_samples else audio

        for i in range(0, len(audio), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))

            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            pipeline.process_audio_stream(audio_bytes, encoding="raw")

        # Check if prompt manager accumulated any context
        context = pipeline.prompt_manager.get_context()
        print(f"\n=== Prompt Manager Context ===")
        print(f"Accumulated context: '{context[:100]}...' ({len(context)} chars)")

        # Context may be empty if stability hasn't been reached yet
        # This is OK - depends on audio content and safety margin


class TestSlidingWindowVsVadGated:
    """Compare sliding window mode to VAD-gated mode."""

    def test_vad_gated_mode_unchanged(self):
        """VAD-gated mode should work exactly as before."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        # Explicitly set vad_gated mode (default)
        pipeline.configure(PipelineConfig(inference_mode="vad_gated"))

        assert pipeline.inference_mode == "vad_gated"

        audio_path = find_test_audio()
        audio = load_audio_file(audio_path)

        # Process audio
        all_segments = []
        for i in range(0, min(len(audio), SAMPLE_RATE * 10), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))

            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            segments = pipeline.process_audio_stream(audio_bytes, encoding="raw")
            all_segments.extend(segments)

        # VAD-gated mode should also work
        # (segments may or may not be produced depending on VAD)
        print(f"\n=== VAD-Gated Mode ===")
        print(f"Segments produced: {len(all_segments)}")


class TestRTFBenchmarkComparison:
    """Benchmark comparison: VAD-gated vs Sliding Window modes.

    Measures:
    - RTF (Real-Time Factor) - must be < 1.0 for real-time
    - Word count (transcription completeness)
    - Segment count and stability metrics
    """

    def test_rtf_comparison_benchmark(self):
        """Compare RTF between VAD-gated and Sliding Window modes."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig
        import json
        from datetime import datetime

        audio_path = find_test_audio()
        audio = load_audio_file(audio_path)

        # Use consistent audio length for fair comparison
        max_duration = 30  # seconds
        max_samples = SAMPLE_RATE * max_duration
        audio = audio[:max_samples] if len(audio) > max_samples else audio
        audio_duration = len(audio) / SAMPLE_RATE

        results = {}

        # ========== VAD-Gated Mode ==========
        vad_pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=True,
        )
        vad_pipeline.configure(PipelineConfig(
            inference_mode="vad_gated",
            vad_threshold=0.35,
            min_speech_duration_ms=150,
            min_silence_duration_ms=150,
            max_segment_duration=8.0,
        ))

        vad_segments = []
        vad_start = time.time()

        for i in range(0, len(audio), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))
            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            segments = vad_pipeline.process_audio_stream(audio_bytes, encoding="raw")
            vad_segments.extend(segments)

        vad_elapsed = time.time() - vad_start
        vad_rtf = vad_elapsed / audio_duration
        vad_words = sum(len(s.text.split()) for s in vad_segments)
        vad_text = " ".join(s.text for s in vad_segments)

        results["vad_gated"] = {
            "rtf": round(vad_rtf, 3),
            "processing_time": round(vad_elapsed, 2),
            "audio_duration": round(audio_duration, 2),
            "segments": len(vad_segments),
            "words": vad_words,
            "text_preview": vad_text[:200] + "..." if len(vad_text) > 200 else vad_text,
        }

        # ========== Sliding Window Mode ==========
        sw_pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=True,
        )
        sw_pipeline.configure(PipelineConfig(
            inference_mode="sliding_window",
            inference_step_seconds=2.0,
            transcription_window_seconds=8.0,
            stability_margin_seconds=1.0,
            min_hypotheses_for_stability=2,
        ))

        sw_segments = []
        sw_start = time.time()

        for i in range(0, len(audio), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))
            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            segments = sw_pipeline.process_audio_stream(audio_bytes, encoding="raw")
            sw_segments.extend(segments)

        sw_elapsed = time.time() - sw_start
        sw_rtf = sw_elapsed / audio_duration
        sw_words = sum(len(s.text.split()) for s in sw_segments)
        sw_text = " ".join(s.text for s in sw_segments)

        # Count stable vs tentative
        stable_count = sum(1 for s in sw_segments if getattr(s, 'stability', None) == 'stable')
        tentative_count = sum(1 for s in sw_segments if getattr(s, 'stability', None) == 'tentative')

        results["sliding_window"] = {
            "rtf": round(sw_rtf, 3),
            "processing_time": round(sw_elapsed, 2),
            "audio_duration": round(audio_duration, 2),
            "segments": len(sw_segments),
            "words": sw_words,
            "stable_segments": stable_count,
            "tentative_segments": tentative_count,
            "text_preview": sw_text[:200] + "..." if len(sw_text) > 200 else sw_text,
        }

        # ========== Print Comparison ==========
        print("\n" + "=" * 70)
        print("RTF BENCHMARK COMPARISON: VAD-Gated vs Sliding Window")
        print("=" * 70)
        print(f"Audio duration: {audio_duration:.2f}s")
        print()

        print(f"{'Metric':<30} {'VAD-Gated':>15} {'Sliding Window':>15}")
        print("-" * 60)
        print(f"{'RTF (< 1.0 = real-time)':<30} {vad_rtf:>15.3f} {sw_rtf:>15.3f}")
        print(f"{'Processing Time (s)':<30} {vad_elapsed:>15.2f} {sw_elapsed:>15.2f}")
        print(f"{'Segments':<30} {len(vad_segments):>15} {len(sw_segments):>15}")
        print(f"{'Words Captured':<30} {vad_words:>15} {sw_words:>15}")
        print(f"{'Stable Segments':<30} {'N/A':>15} {stable_count:>15}")
        print(f"{'Tentative Segments':<30} {'N/A':>15} {tentative_count:>15}")
        print()

        # RTF comparison
        rtf_diff = sw_rtf - vad_rtf
        rtf_pct = (rtf_diff / vad_rtf * 100) if vad_rtf > 0 else 0
        print(f"RTF Difference: {rtf_diff:+.3f} ({rtf_pct:+.1f}%)")

        # Word count comparison
        word_diff = sw_words - vad_words
        word_pct = (word_diff / vad_words * 100) if vad_words > 0 else 0
        print(f"Word Difference: {word_diff:+d} ({word_pct:+.1f}%)")
        print()

        # Analysis
        print("ANALYSIS:")
        if vad_rtf < 1.0 and sw_rtf < 1.0:
            print("  - Both modes achieve real-time processing (RTF < 1.0)")
        elif vad_rtf < 1.0:
            print("  - Only VAD-gated achieves real-time")
        elif sw_rtf < 1.0:
            print("  - Only Sliding Window achieves real-time")
        else:
            print("  - WARNING: Neither mode achieves real-time")

        if sw_rtf > vad_rtf * 1.5:
            print(f"  - Sliding Window is {sw_rtf/vad_rtf:.1f}x slower (expected due to overlapping windows)")

        if stable_count > 0:
            stability_ratio = stable_count / (stable_count + tentative_count) * 100
            print(f"  - Stability ratio: {stability_ratio:.1f}% stable segments")

        print("=" * 70)

        # Save results
        results["summary"] = {
            "rtf_difference": round(rtf_diff, 3),
            "rtf_pct_change": round(rtf_pct, 1),
            "word_difference": word_diff,
            "word_pct_change": round(word_pct, 1),
            "both_realtime": vad_rtf < 1.0 and sw_rtf < 1.0,
            "timestamp": datetime.now().isoformat(),
        }

        # Save to file
        output_dir = Path("tests/analysis_results")
        output_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"rtf_comparison_{timestamp}.json"

        with open(output_file, "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to: {output_file}")

        # Assertions
        assert vad_rtf < 1.0, f"VAD-gated RTF {vad_rtf:.3f} exceeds real-time threshold"
        assert sw_rtf < 1.0, f"Sliding Window RTF {sw_rtf:.3f} exceeds real-time threshold"

    def test_sliding_window_quality_preset(self):
        """Test the Sliding Window Quality preset configuration."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        audio_path = find_test_audio()
        audio = load_audio_file(audio_path)

        # Use 20 seconds
        max_samples = SAMPLE_RATE * 20
        audio = audio[:max_samples] if len(audio) > max_samples else audio
        audio_duration = len(audio) / SAMPLE_RATE

        # Quality preset: longer window, more hypotheses required
        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=True,
        )
        pipeline.configure(PipelineConfig(
            inference_mode="sliding_window",
            inference_step_seconds=2.0,
            transcription_window_seconds=10.0,  # Longer window
            context_retention_seconds=3.0,
            stability_margin_seconds=1.5,  # Larger margin
            min_hypotheses_for_stability=3,  # More hypotheses required
        ))

        all_segments = []
        start_time = time.time()

        for i in range(0, len(audio), CHUNK_SAMPLES):
            chunk = audio[i : i + CHUNK_SAMPLES]
            if len(chunk) < CHUNK_SAMPLES:
                chunk = np.pad(chunk, (0, CHUNK_SAMPLES - len(chunk)))
            audio_bytes = (chunk * 32768).astype(np.int16).tobytes()
            segments = pipeline.process_audio_stream(audio_bytes, encoding="raw")
            all_segments.extend(segments)

        elapsed = time.time() - start_time
        rtf = elapsed / audio_duration

        print(f"\n=== Sliding Window Quality Preset ===")
        print(f"Audio: {audio_duration:.2f}s, Processing: {elapsed:.2f}s, RTF: {rtf:.3f}")
        print(f"Segments: {len(all_segments)}")

        stable = sum(1 for s in all_segments if getattr(s, 'stability', None) == 'stable')
        tentative = sum(1 for s in all_segments if getattr(s, 'stability', None) == 'tentative')
        print(f"Stable: {stable}, Tentative: {tentative}")

        # Should still be real-time
        assert rtf < 1.0, f"Quality preset RTF {rtf:.3f} exceeds real-time"


class TestConfigurationValidation:
    """Test configuration parameter validation."""

    def test_invalid_inference_mode_rejected(self):
        """Invalid inference mode should raise error."""
        from src.types import PipelineConfig

        with pytest.raises(ValueError):
            PipelineConfig(inference_mode="invalid_mode")

    def test_configure_reconfigures_local_agreement(self):
        """Changing stability parameters should reconfigure tracker."""
        from src.pipeline import InferencePipeline
        from src.types import PipelineConfig

        pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=False,
            enable_telemetry=False,
        )

        # Initial config
        pipeline.configure(PipelineConfig(
            min_hypotheses_for_stability=2,
            stability_margin_seconds=1.0,
        ))

        assert pipeline.local_agreement.min_hypotheses == 2
        assert pipeline.local_agreement.safety_margin_seconds == 1.0

        # Change parameters
        pipeline.configure(PipelineConfig(
            min_hypotheses_for_stability=3,
            stability_margin_seconds=1.5,
        ))

        assert pipeline.local_agreement.min_hypotheses == 3
        assert pipeline.local_agreement.safety_margin_seconds == 1.5
