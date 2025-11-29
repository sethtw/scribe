"""Transcription Threshold Analysis Test Script.

This script analyzes how different pipeline threshold configurations affect
transcription behavior, including interim update frequency, final segment
timing, and overall transcription quality.

Usage:
    python -m pytest tests/test_threshold_analysis.py -v -s

    Or run directly:
    python tests/test_threshold_analysis.py

The script tests 7 preset configurations against a sample audio file and
produces a detailed comparison report.
"""

import json
import os
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import Counter

import numpy as np
import numpy.typing as npt

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.types import PipelineConfig, AlignedSegment
from src.pipeline import InferencePipeline


# ============================================================================
# Test Configurations
# ============================================================================

TEST_CONFIGURATIONS = {
    "default": {
        "description": "Baseline configuration with default values",
        "config": PipelineConfig(),
    },
    "low_latency": {
        "description": "Minimize time to first interim, faster response",
        "config": PipelineConfig(
            interim_interval=0.5,
            min_silence_to_segment=0.1,
            max_interim_duration=1.0,
            min_speech_duration=0.3,
        ),
    },
    "high_stability": {
        "description": "Prioritize accurate finals over interim speed",
        "config": PipelineConfig(
            interim_interval=2.5,
            min_silence_to_segment=0.6,
            max_segment_duration=10.0,
            min_speech_duration=1.0,
        ),
    },
    "aggressive_vad": {
        "description": "Higher threshold, fewer false positives",
        "config": PipelineConfig(
            vad_threshold=0.7,
            min_speech_duration_ms=350,
        ),
    },
    "lenient_vad": {
        "description": "Lower threshold, capture soft speech",
        "config": PipelineConfig(
            vad_threshold=0.3,
            min_speech_duration_ms=150,
        ),
    },
    "short_segments": {
        "description": "More frequent finalization",
        "config": PipelineConfig(
            max_segment_duration=3.0,
            min_silence_to_segment=0.2,
        ),
    },
    "long_segments": {
        "description": "Fewer, longer segments",
        "config": PipelineConfig(
            max_segment_duration=15.0,
            min_silence_to_segment=0.8,
        ),
    },
    # ========== Round 1 Configurations ==========
    "balanced_low_latency": {
        "description": "Fast interims without garbled text (fix low_latency)",
        "config": PipelineConfig(
            interim_interval=0.75,
            max_interim_duration=2.0,
            min_silence_to_segment=0.2,
            min_speech_duration=0.3,
        ),
    },
    "fixed_high_stability": {
        "description": "High confidence without content loss (fix high_stability)",
        "config": PipelineConfig(
            interim_interval=2.0,
            max_interim_duration=4.0,
            min_silence_to_segment=0.4,
            max_segment_duration=8.0,
            inactivity_timeout=2.0,
        ),
    },
    "conversation": {
        "description": "Optimized for back-and-forth dialogue",
        "config": PipelineConfig(
            min_silence_to_segment=0.15,
            max_segment_duration=4.0,
            interim_interval=1.0,
            max_interim_duration=2.5,
            min_speech_duration=0.2,
        ),
    },
    "presentation": {
        "description": "Long-form speech with quality focus",
        "config": PipelineConfig(
            max_segment_duration=12.0,
            min_silence_to_segment=0.5,
            interim_interval=2.0,
            max_interim_duration=4.0,
            inactivity_timeout=2.5,
        ),
    },
    "max_context": {
        "description": "Test if larger interim window improves accuracy",
        "config": PipelineConfig(
            max_interim_duration=6.0,
            interim_interval=1.5,
            max_segment_duration=8.0,
        ),
    },
    # ========== Round 2 Configurations ==========
    # Based on Round 1: presentation had highest confidence (0.860) but lost content
    # Goal: Get presentation-level confidence without losing content
    "presentation_fixed": {
        "description": "Presentation quality with faster flush (fix content loss)",
        "config": PipelineConfig(
            max_segment_duration=12.0,
            min_silence_to_segment=0.5,
            interim_interval=2.0,
            max_interim_duration=4.0,
            inactivity_timeout=1.5,  # Faster flush than 2.5
        ),
    },
    # Based on Round 1: conversation had lower confidence (0.726) due to 0.15s silence
    # Test if 0.2s silence improves quality
    "conversation_v2": {
        "description": "Conversation with 0.2s silence (vs 0.15)",
        "config": PipelineConfig(
            min_silence_to_segment=0.2,  # Up from 0.15
            max_segment_duration=4.0,
            interim_interval=1.0,
            max_interim_duration=2.5,
            min_speech_duration=0.2,
        ),
    },
    # Based on Round 1: balanced_low_latency got 1.0s, can we get 0.75s?
    "ultra_responsive": {
        "description": "Test if 0.6s interim_interval works",
        "config": PipelineConfig(
            interim_interval=0.6,  # Faster than 0.75
            max_interim_duration=1.5,  # Smaller than 2.0 but bigger than 1.0
            min_silence_to_segment=0.2,
            min_speech_duration=0.25,
        ),
    },
    # Based on Round 1: max_context and fixed_high_stability both got 0.806
    # Test if even more context (8s) improves confidence
    "ultra_context": {
        "description": "Test 8s max_interim_duration for quality",
        "config": PipelineConfig(
            max_interim_duration=8.0,  # Up from 6.0
            interim_interval=1.5,
            max_segment_duration=10.0,
            min_silence_to_segment=0.4,
        ),
    },
    # Combine best of fixed_high_stability + faster interims
    "quality_responsive": {
        "description": "High quality with 1.0s interim interval",
        "config": PipelineConfig(
            interim_interval=1.0,  # Faster than 2.0
            max_interim_duration=4.0,
            min_silence_to_segment=0.4,
            max_segment_duration=8.0,
            inactivity_timeout=2.0,
        ),
    },
    # ========== Round 3 Configurations ==========
    # Based on Round 2: quality_responsive is best (65 words, 0.806, 1.0s)
    # Goal: Can we improve confidence without losing content or speed?

    # Test max_segment_duration boundary - maybe 7s is better than 8s?
    "qr_segment_7s": {
        "description": "quality_responsive with 7s max segment",
        "config": PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=4.0,
            min_silence_to_segment=0.4,
            max_segment_duration=7.0,  # Down from 8.0
            inactivity_timeout=2.0,
        ),
    },
    # Test max_segment_duration=6s (short_segments was 3s, default is 5s)
    "qr_segment_6s": {
        "description": "quality_responsive with 6s max segment",
        "config": PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=4.0,
            min_silence_to_segment=0.4,
            max_segment_duration=6.0,  # Down from 8.0
            inactivity_timeout=2.0,
        ),
    },
    # Test if longer max_interim_duration improves confidence
    "qr_interim_5s": {
        "description": "quality_responsive with 5s max_interim_duration",
        "config": PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=5.0,  # Up from 4.0
            min_silence_to_segment=0.4,
            max_segment_duration=8.0,
            inactivity_timeout=2.0,
        ),
    },
    # Test if shorter inactivity_timeout helps catch endings
    "qr_fast_flush": {
        "description": "quality_responsive with 1.5s inactivity timeout",
        "config": PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=4.0,
            min_silence_to_segment=0.4,
            max_segment_duration=8.0,
            inactivity_timeout=1.5,  # Down from 2.0
        ),
    },
    # Test min_silence_to_segment=0.3 (default) instead of 0.4
    "qr_silence_03": {
        "description": "quality_responsive with 0.3s silence threshold",
        "config": PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=4.0,
            min_silence_to_segment=0.3,  # Down from 0.4
            max_segment_duration=8.0,
            inactivity_timeout=2.0,
        ),
    },
    # Ultimate attempt: combine all potential improvements
    "optimal_candidate": {
        "description": "Best combination of all learnings",
        "config": PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=5.0,  # More context
            min_silence_to_segment=0.35,  # Between 0.3 and 0.4
            max_segment_duration=7.0,  # Sweet spot?
            inactivity_timeout=1.5,  # Faster flush
        ),
    },
}


# ============================================================================
# Phased Configuration Definitions
# ============================================================================

# Phase 1 configs: Optimized for fast initial response (first N seconds)
PHASE1_CONFIGS = {
    "fast_start": PipelineConfig(
        interim_interval=0.75,
        max_interim_duration=2.0,
        min_silence_to_segment=0.2,
        min_speech_duration=0.3,
    ),
    "ultra_fast": PipelineConfig(
        interim_interval=0.5,
        max_interim_duration=1.5,
        min_silence_to_segment=0.15,
        min_speech_duration=0.2,
    ),
    "balanced_start": PipelineConfig(
        interim_interval=1.0,
        max_interim_duration=2.5,
        min_silence_to_segment=0.25,
        min_speech_duration=0.3,
    ),
}

# Phase 2 configs: Optimized for quality (after initial period)
PHASE2_CONFIGS = {
    "quality_mode": PipelineConfig(
        interim_interval=1.0,
        max_interim_duration=4.0,
        min_silence_to_segment=0.4,
        max_segment_duration=8.0,
        inactivity_timeout=2.0,
    ),
    "high_quality": PipelineConfig(
        interim_interval=1.5,
        max_interim_duration=5.0,
        min_silence_to_segment=0.5,
        max_segment_duration=10.0,
        inactivity_timeout=2.0,
    ),
    "max_accuracy": PipelineConfig(
        interim_interval=2.0,
        max_interim_duration=6.0,
        min_silence_to_segment=0.5,
        max_segment_duration=12.0,
        inactivity_timeout=2.5,
    ),
    "long_context": PipelineConfig(
        interim_interval=1.5,
        max_interim_duration=6.0,
        min_silence_to_segment=0.4,
        max_segment_duration=8.0,
        inactivity_timeout=2.0,
    ),
}


# ============================================================================
# Metrics Collection
# ============================================================================

@dataclass
class InterimMetric:
    """Metrics for a single interim update."""
    session_time: float  # When interim was sent (seconds)
    audio_duration: float  # Duration of audio transcribed
    word_count: int
    confidence: float
    text: str
    has_repetition: bool  # Hallucination indicator


@dataclass
class FinalMetric:
    """Metrics for a single final segment."""
    session_time: float  # When segment was finalized
    start_time: float
    end_time: float
    duration: float
    speaker_id: str
    confidence: float
    text: str
    word_count: int


@dataclass
class ConfigurationResult:
    """Complete results for one configuration run."""
    config_name: str
    config_description: str
    config_values: Dict[str, Any]

    # Timing metrics
    run_duration_seconds: float = 0.0
    audio_duration_seconds: float = 0.0

    # Interim metrics
    interim_updates: List[InterimMetric] = field(default_factory=list)
    total_interim_count: int = 0
    avg_time_to_first_interim: float = 0.0
    avg_interim_interval: float = 0.0
    interim_repetition_count: int = 0

    # Final metrics
    final_segments: List[FinalMetric] = field(default_factory=list)
    total_final_count: int = 0
    total_word_count: int = 0
    avg_segment_duration: float = 0.0
    avg_confidence: float = 0.0

    # Full transcript
    full_transcript: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "config_name": self.config_name,
            "config_description": self.config_description,
            "config_values": self.config_values,
            "run_duration_seconds": self.run_duration_seconds,
            "audio_duration_seconds": self.audio_duration_seconds,
            "interim_metrics": {
                "total_count": self.total_interim_count,
                "avg_time_to_first": self.avg_time_to_first_interim,
                "avg_interval": self.avg_interim_interval,
                "repetition_count": self.interim_repetition_count,
                "updates": [asdict(m) for m in self.interim_updates],
            },
            "final_metrics": {
                "total_count": self.total_final_count,
                "total_word_count": self.total_word_count,
                "avg_segment_duration": self.avg_segment_duration,
                "avg_confidence": self.avg_confidence,
                "segments": [asdict(m) for m in self.final_segments],
            },
            "full_transcript": self.full_transcript,
        }


# ============================================================================
# Audio Loading and Streaming Simulation
# ============================================================================

def load_audio_file(audio_path: str | Path) -> npt.NDArray[np.float32]:
    """Load audio file as 16kHz mono float32.

    Args:
        audio_path: Path to audio file (MP3, WAV, etc.)

    Returns:
        Audio samples as float32 array at 16kHz
    """
    try:
        import librosa
    except ImportError:
        raise RuntimeError(
            "librosa required for audio loading. Install with: pip install librosa"
        )

    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Load and resample to 16kHz mono
    audio, _ = librosa.load(str(audio_path), sr=16000, mono=True)
    return audio.astype(np.float32)


def stream_audio_chunks(
    audio: npt.NDArray[np.float32],
    chunk_duration_ms: int = 500,
    sample_rate: int = 16000,
) -> List[bytes]:
    """Convert audio array to list of byte chunks for streaming simulation.

    Args:
        audio: Float32 audio samples
        chunk_duration_ms: Duration of each chunk in milliseconds
        sample_rate: Sample rate in Hz

    Returns:
        List of byte chunks (16-bit PCM)
    """
    chunk_samples = int(chunk_duration_ms * sample_rate / 1000)
    chunks = []

    for i in range(0, len(audio), chunk_samples):
        chunk_audio = audio[i:i + chunk_samples]
        # Convert to 16-bit PCM bytes
        audio_int16 = (chunk_audio * 32768.0).astype(np.int16)
        chunks.append(audio_int16.tobytes())

    return chunks


# ============================================================================
# Repetition Detection (for hallucination analysis)
# ============================================================================

def detect_repetition(text: str, threshold: float = 0.25) -> bool:
    """Detect hallucinated repetitions in transcription.

    Args:
        text: Text to analyze
        threshold: Ratio threshold for repetition detection

    Returns:
        True if repetition detected
    """
    if not text or len(text) < 10:
        return False

    words = text.lower().split()
    if len(words) < 3:
        return False

    # Check for repeated single words
    word_counts = Counter(words)
    most_common = word_counts.most_common(1)
    if most_common:
        word, count = most_common[0]
        if count >= 3 and count / len(words) > 0.4:
            return True

    # Check for consecutive repeated words
    consecutive_count = 1
    for i in range(1, len(words)):
        if words[i] == words[i - 1]:
            consecutive_count += 1
            if consecutive_count >= 3:
                return True
        else:
            consecutive_count = 1

    # Check for repeated phrases
    for ngram_size in [2, 3, 4]:
        if len(words) < ngram_size * 2:
            continue
        ngrams = [
            " ".join(words[j:j + ngram_size])
            for j in range(len(words) - ngram_size + 1)
        ]
        counts = Counter(ngrams)
        most_common = counts.most_common(1)
        if most_common:
            phrase, count = most_common[0]
            if count >= 3 or (count >= 2 and count / len(ngrams) > threshold):
                return True

    return False


# ============================================================================
# Analysis Runner
# ============================================================================

class ThresholdAnalyzer:
    """Runs threshold analysis across multiple configurations."""

    def __init__(
        self,
        audio_path: str | Path,
        chunk_duration_ms: int = 500,
        enable_diarization: bool = False,
    ):
        """Initialize analyzer.

        Args:
            audio_path: Path to audio file
            chunk_duration_ms: Chunk size for streaming simulation
            enable_diarization: Whether to enable speaker diarization
        """
        self.audio_path = Path(audio_path)
        self.chunk_duration_ms = chunk_duration_ms
        self.enable_diarization = enable_diarization

        # Load audio once
        print(f"Loading audio file: {self.audio_path}")
        self.audio = load_audio_file(self.audio_path)
        self.audio_duration = len(self.audio) / 16000
        print(f"Audio duration: {self.audio_duration:.2f}s")

        # Prepare chunks
        self.chunks = stream_audio_chunks(
            self.audio,
            chunk_duration_ms=chunk_duration_ms,
        )
        print(f"Split into {len(self.chunks)} chunks of {chunk_duration_ms}ms each")

        # Initialize pipeline once (reuse for all configs)
        print("Initializing pipeline...")
        self.pipeline = InferencePipeline(
            enable_vad=True,
            enable_diarization=enable_diarization,
        )
        print("Pipeline ready")

        # Store results
        self.results: Dict[str, ConfigurationResult] = {}

    def run_configuration(
        self,
        config_name: str,
        config: PipelineConfig,
        description: str,
    ) -> ConfigurationResult:
        """Run analysis for a single configuration.

        Args:
            config_name: Name identifier for the configuration
            config: PipelineConfig to apply
            description: Human-readable description

        Returns:
            ConfigurationResult with all metrics
        """
        print(f"\n{'='*60}")
        print(f"Running configuration: {config_name}")
        print(f"Description: {description}")
        print(f"{'='*60}")

        # Reset and configure pipeline
        self.pipeline.reset()
        self.pipeline.configure(config)

        # Initialize result
        result = ConfigurationResult(
            config_name=config_name,
            config_description=description,
            config_values=config.to_dict(),
            audio_duration_seconds=self.audio_duration,
        )

        # Track timing
        start_time = time.time()
        session_time = 0.0
        first_interim_time: Optional[float] = None
        last_interim_time: Optional[float] = None
        interim_times: List[float] = []

        # Process all chunks
        all_segments: List[AlignedSegment] = []

        for i, chunk in enumerate(self.chunks):
            chunk_duration = len(chunk) // 2 / 16000  # bytes / 2 (16-bit) / sample_rate
            session_time += chunk_duration

            # Process chunk
            segments = self.pipeline.process_audio_stream(chunk, encoding="raw")

            # Collect metrics from returned segments
            for seg in segments:
                if seg.is_final:
                    # Final segment
                    metric = FinalMetric(
                        session_time=session_time,
                        start_time=seg.start,
                        end_time=seg.end,
                        duration=seg.duration,
                        speaker_id=seg.speaker_id,
                        confidence=seg.confidence,
                        text=seg.text,
                        word_count=len(seg.text.split()),
                    )
                    result.final_segments.append(metric)
                    all_segments.append(seg)
                    print(f"  [FINAL] {seg.start:.2f}s-{seg.end:.2f}s: {seg.text[:50]}...")
                else:
                    # Interim segment
                    has_rep = detect_repetition(seg.text)
                    metric = InterimMetric(
                        session_time=session_time,
                        audio_duration=seg.duration,
                        word_count=len(seg.text.split()),
                        confidence=seg.confidence,
                        text=seg.text,
                        has_repetition=has_rep,
                    )
                    result.interim_updates.append(metric)

                    if first_interim_time is None:
                        first_interim_time = session_time
                    if last_interim_time is not None:
                        interim_times.append(session_time - last_interim_time)
                    last_interim_time = session_time

                    if has_rep:
                        result.interim_repetition_count += 1

                    print(f"  [INTERIM] {seg.text[:50]}... (rep={has_rep})")

        # Calculate final metrics
        result.run_duration_seconds = time.time() - start_time
        result.total_interim_count = len(result.interim_updates)
        result.total_final_count = len(result.final_segments)

        if first_interim_time is not None:
            result.avg_time_to_first_interim = first_interim_time

        if interim_times:
            result.avg_interim_interval = sum(interim_times) / len(interim_times)

        if result.final_segments:
            result.total_word_count = sum(s.word_count for s in result.final_segments)
            result.avg_segment_duration = sum(s.duration for s in result.final_segments) / len(result.final_segments)
            result.avg_confidence = sum(s.confidence for s in result.final_segments) / len(result.final_segments)
            result.full_transcript = " ".join(s.text for s in result.final_segments)

        print(f"\nResults for {config_name}:")
        print(f"  Interims: {result.total_interim_count}")
        print(f"  Finals: {result.total_final_count}")
        print(f"  Total words: {result.total_word_count}")
        print(f"  Run time: {result.run_duration_seconds:.2f}s")

        self.results[config_name] = result
        return result

    def run_phased_configuration(
        self,
        config_name: str,
        phase1_config: PipelineConfig,
        phase2_config: PipelineConfig,
        switch_time_seconds: float = 5.0,
        description: str = "",
    ) -> ConfigurationResult:
        """Run analysis with config switch at specified time.

        Args:
            config_name: Name identifier for the configuration
            phase1_config: Initial config (fast response)
            phase2_config: Quality config (after switch_time)
            switch_time_seconds: When to switch configs
            description: Human-readable description

        Returns:
            ConfigurationResult with all metrics
        """
        print(f"\n{'='*60}")
        print(f"Running PHASED configuration: {config_name}")
        print(f"Description: {description}")
        print(f"Switch time: {switch_time_seconds}s")
        print(f"{'='*60}")

        # Reset and configure with Phase 1
        self.pipeline.reset()
        self.pipeline.configure(phase1_config)
        current_phase = 1

        # Initialize result
        result = ConfigurationResult(
            config_name=config_name,
            config_description=description,
            config_values={
                "phase1": phase1_config.to_dict(),
                "phase2": phase2_config.to_dict(),
                "switch_time": switch_time_seconds,
            },
            audio_duration_seconds=self.audio_duration,
        )

        # Track timing
        start_time = time.time()
        session_time = 0.0
        first_interim_time: Optional[float] = None
        last_interim_time: Optional[float] = None
        interim_times: List[float] = []

        # Process all chunks
        all_segments: List[AlignedSegment] = []

        for i, chunk in enumerate(self.chunks):
            chunk_duration = len(chunk) // 2 / 16000
            session_time += chunk_duration

            # Check if we need to switch configs
            if current_phase == 1 and session_time >= switch_time_seconds:
                print(f"  [SWITCH] Phase 1 -> Phase 2 at {session_time:.2f}s")
                self.pipeline.configure(phase2_config)
                current_phase = 2

            # Process chunk
            segments = self.pipeline.process_audio_stream(chunk, encoding="raw")

            # Collect metrics
            for seg in segments:
                if seg.is_final:
                    metric = FinalMetric(
                        session_time=session_time,
                        start_time=seg.start,
                        end_time=seg.end,
                        duration=seg.duration,
                        speaker_id=seg.speaker_id,
                        confidence=seg.confidence,
                        text=seg.text,
                        word_count=len(seg.text.split()),
                    )
                    result.final_segments.append(metric)
                    all_segments.append(seg)
                    phase_label = "P1" if seg.end <= switch_time_seconds else "P2"
                    print(f"  [{phase_label}][FINAL] {seg.start:.2f}s-{seg.end:.2f}s: {seg.text[:50]}...")
                else:
                    has_rep = detect_repetition(seg.text)
                    metric = InterimMetric(
                        session_time=session_time,
                        audio_duration=seg.duration,
                        word_count=len(seg.text.split()),
                        confidence=seg.confidence,
                        text=seg.text,
                        has_repetition=has_rep,
                    )
                    result.interim_updates.append(metric)

                    if first_interim_time is None:
                        first_interim_time = session_time
                    if last_interim_time is not None:
                        interim_times.append(session_time - last_interim_time)
                    last_interim_time = session_time

                    if has_rep:
                        result.interim_repetition_count += 1

                    phase_label = "P1" if session_time <= switch_time_seconds else "P2"
                    print(f"  [{phase_label}][INTERIM] {seg.text[:40]}... (rep={has_rep})")

        # Calculate final metrics
        result.run_duration_seconds = time.time() - start_time
        result.total_interim_count = len(result.interim_updates)
        result.total_final_count = len(result.final_segments)

        if first_interim_time is not None:
            result.avg_time_to_first_interim = first_interim_time

        if interim_times:
            result.avg_interim_interval = sum(interim_times) / len(interim_times)

        if result.final_segments:
            result.total_word_count = sum(s.word_count for s in result.final_segments)
            result.avg_segment_duration = sum(s.duration for s in result.final_segments) / len(result.final_segments)
            result.avg_confidence = sum(s.confidence for s in result.final_segments) / len(result.final_segments)
            result.full_transcript = " ".join(s.text for s in result.final_segments)

        print(f"\nResults for {config_name}:")
        print(f"  Interims: {result.total_interim_count}")
        print(f"  Finals: {result.total_final_count}")
        print(f"  Total words: {result.total_word_count}")
        print(f"  Avg Confidence: {result.avg_confidence:.3f}")
        print(f"  Run time: {result.run_duration_seconds:.2f}s")

        self.results[config_name] = result
        return result

    def run_all_configurations(self) -> Dict[str, ConfigurationResult]:
        """Run analysis for all predefined configurations.

        Returns:
            Dictionary of config_name -> ConfigurationResult
        """
        for name, cfg in TEST_CONFIGURATIONS.items():
            self.run_configuration(
                config_name=name,
                config=cfg["config"],
                description=cfg["description"],
            )
        return self.results

    def generate_report(self) -> str:
        """Generate human-readable comparison report.

        Returns:
            Markdown-formatted report string
        """
        lines = [
            "# Threshold Analysis Report",
            "",
            f"**Audio File**: {self.audio_path.name}",
            f"**Duration**: {self.audio_duration:.2f}s",
            f"**Chunk Size**: {self.chunk_duration_ms}ms",
            f"**Diarization**: {'Enabled' if self.enable_diarization else 'Disabled'}",
            "",
            "## Configuration Comparison",
            "",
            "| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |",
            "|--------|----------|--------|-------|--------------|----------------|---------------------|",
        ]

        for name, result in self.results.items():
            lines.append(
                f"| {name} | {result.total_interim_count} | {result.total_final_count} | "
                f"{result.total_word_count} | {result.avg_segment_duration:.2f}s | "
                f"{result.avg_confidence:.3f} | {result.avg_time_to_first_interim:.2f}s |"
            )

        lines.extend([
            "",
            "## Detailed Results",
            "",
        ])

        for name, result in self.results.items():
            lines.extend([
                f"### {name}",
                f"**Description**: {result.config_description}",
                "",
                "**Key Config Values**:",
                f"- VAD Threshold: {result.config_values.get('vad_threshold', 'default')}",
                f"- Min Silence to Segment: {result.config_values.get('min_silence_to_segment', 'default')}s",
                f"- Max Segment Duration: {result.config_values.get('max_segment_duration', 'default')}s",
                f"- Interim Interval: {result.config_values.get('interim_interval', 'default')}s",
                "",
                "**Metrics**:",
                f"- Total Interim Updates: {result.total_interim_count}",
                f"- Interim Repetitions (hallucinations): {result.interim_repetition_count}",
                f"- Total Final Segments: {result.total_final_count}",
                f"- Total Words: {result.total_word_count}",
                f"- Average Segment Duration: {result.avg_segment_duration:.2f}s",
                f"- Average Confidence: {result.avg_confidence:.3f}",
                f"- Processing Time: {result.run_duration_seconds:.2f}s",
                "",
                "**Transcript Preview** (first 200 chars):",
                f"```",
                f"{result.full_transcript[:200]}...",
                f"```",
                "",
            ])

        # Add recommendations
        lines.extend([
            "## Recommendations",
            "",
            "Based on the analysis:",
            "",
        ])

        # Find best configs for different use cases
        if self.results:
            # Fastest interim response
            fastest_interim = min(
                self.results.items(),
                key=lambda x: x[1].avg_time_to_first_interim if x[1].avg_time_to_first_interim > 0 else float('inf')
            )
            lines.append(f"- **Fastest Interim Response**: {fastest_interim[0]} ({fastest_interim[1].avg_time_to_first_interim:.2f}s)")

            # Most words (best coverage)
            most_words = max(self.results.items(), key=lambda x: x[1].total_word_count)
            lines.append(f"- **Best Coverage**: {most_words[0]} ({most_words[1].total_word_count} words)")

            # Highest confidence
            highest_conf = max(
                self.results.items(),
                key=lambda x: x[1].avg_confidence if x[1].avg_confidence > 0 else 0
            )
            lines.append(f"- **Highest Confidence**: {highest_conf[0]} ({highest_conf[1].avg_confidence:.3f})")

            # Fewest hallucinations
            fewest_halluc = min(self.results.items(), key=lambda x: x[1].interim_repetition_count)
            lines.append(f"- **Fewest Hallucinations**: {fewest_halluc[0]} ({fewest_halluc[1].interim_repetition_count})")

        lines.extend([
            "",
            "## Non-Customizable Factors",
            "",
            "The following pipeline factors are hardcoded and cannot be configured:",
            "",
            "| Factor | Value | Location | Impact |",
            "|--------|-------|----------|--------|",
            "| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |",
            "| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |",
            "| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |",
            "| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |",
            "",
        ])

        return "\n".join(lines)

    def save_results(self, output_dir: str | Path) -> tuple[Path, Path]:
        """Save results to JSON and markdown files.

        Args:
            output_dir: Directory to save results

        Returns:
            Tuple of (json_path, markdown_path)
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = time.strftime("%Y%m%d_%H%M%S")

        # Save JSON
        json_path = output_dir / f"threshold_analysis_{timestamp}.json"
        json_data = {
            "metadata": {
                "audio_file": str(self.audio_path),
                "audio_duration": self.audio_duration,
                "chunk_duration_ms": self.chunk_duration_ms,
                "diarization_enabled": self.enable_diarization,
                "timestamp": timestamp,
            },
            "results": {name: r.to_dict() for name, r in self.results.items()},
        }
        with open(json_path, "w") as f:
            json.dump(json_data, f, indent=2)
        print(f"Saved JSON results to: {json_path}")

        # Save Markdown report
        md_path = output_dir / f"threshold_analysis_{timestamp}.md"
        report = self.generate_report()
        with open(md_path, "w") as f:
            f.write(report)
        print(f"Saved Markdown report to: {md_path}")

        return json_path, md_path


# ============================================================================
# Pytest Test Functions
# ============================================================================

def find_sample_audio() -> Optional[Path]:
    """Find the sample audio file in multiple possible locations.

    Prefers sample_speech_2min.mp3 (actual D&D game session) over sample_speech.mp3
    (YouTuber sample) for more representative testing.

    Returns:
        Path to sample audio, or None if not found
    """
    # Priority 1: New 2-minute D&D session sample (more representative)
    candidates_2min = [
        # Docker mount location
        Path("/app/test_audio/sample_speech_2min.mp3"),
        # Local development (relative to test file)
        Path(__file__).parent.parent.parent / "frontend" / "public" / "sample_speech_2min.mp3",
        # Backend tests directory (for manual copy)
        Path(__file__).parent / "test_audio" / "sample_speech_2min.mp3",
    ]

    for path in candidates_2min:
        if path.exists():
            print(f"Using new D&D session sample: {path}")
            return path

    # Fallback: Original sample (for backwards compatibility)
    candidates_original = [
        # Docker mount location
        Path("/app/test_audio/sample_speech.mp3"),
        # Local development (relative to test file)
        Path(__file__).parent.parent.parent / "frontend" / "public" / "sample_speech.mp3",
        # Backend tests directory (for manual copy)
        Path(__file__).parent / "test_audio" / "sample_speech.mp3",
    ]

    for path in candidates_original:
        if path.exists():
            print(f"Using original sample (fallback): {path}")
            return path

    return None


def test_threshold_analysis():
    """Main test function that runs the full threshold analysis.

    This test:
    1. Loads the sample audio file
    2. Tests all 7 configurations
    3. Generates comparison report
    4. Saves results to files
    """
    # Find sample audio
    audio_path = find_sample_audio()

    if audio_path is None:
        import pytest
        pytest.skip("Sample audio not found in any location")

    # Run analysis
    analyzer = ThresholdAnalyzer(
        audio_path=audio_path,
        chunk_duration_ms=500,
        enable_diarization=False,  # Disable for faster testing
    )

    results = analyzer.run_all_configurations()

    # Verify results
    assert len(results) == len(TEST_CONFIGURATIONS), "Not all configurations were tested"

    for name, result in results.items():
        assert result.config_name == name
        assert result.audio_duration_seconds > 0
        # At least some configuration should produce output

    # Check that at least one config produced transcription
    total_finals = sum(r.total_final_count for r in results.values())
    assert total_finals > 0, "No final segments produced by any configuration"

    # Generate and print report
    report = analyzer.generate_report()
    print("\n" + report)

    # Save results
    output_dir = Path(__file__).parent / "analysis_results"
    json_path, md_path = analyzer.save_results(output_dir)

    assert json_path.exists()
    assert md_path.exists()


def test_single_configuration():
    """Test running a single configuration (faster for development)."""
    audio_path = find_sample_audio()

    if audio_path is None:
        import pytest
        pytest.skip("Sample audio not found in any location")

    analyzer = ThresholdAnalyzer(
        audio_path=audio_path,
        chunk_duration_ms=500,
        enable_diarization=False,
    )

    # Just test default configuration
    result = analyzer.run_configuration(
        config_name="default",
        config=PipelineConfig(),
        description="Default configuration",
    )

    assert result.config_name == "default"
    assert result.audio_duration_seconds > 0


def test_phased_configurations():
    """Test phased configuration approach - switch configs mid-stream.

    This tests the hypothesis that starting with fast response then
    switching to quality mode produces better overall results.
    """
    audio_path = find_sample_audio()

    if audio_path is None:
        import pytest
        pytest.skip("Sample audio not found in any location")

    analyzer = ThresholdAnalyzer(
        audio_path=audio_path,
        chunk_duration_ms=500,
        enable_diarization=False,
    )

    # First, run quality_responsive as baseline for comparison
    analyzer.run_configuration(
        config_name="baseline_quality_responsive",
        config=PipelineConfig(
            interim_interval=1.0,
            max_interim_duration=4.0,
            min_silence_to_segment=0.4,
            max_segment_duration=8.0,
            inactivity_timeout=2.0,
        ),
        description="Baseline: quality_responsive (single config)",
    )

    # Test all combinations of phase1 and phase2 configs
    phased_tests = []

    # Round 1: Initial combinations (switch at 5s)
    for p1_name, p1_config in PHASE1_CONFIGS.items():
        for p2_name, p2_config in PHASE2_CONFIGS.items():
            phased_tests.append({
                "name": f"phased_{p1_name}_to_{p2_name}_5s",
                "phase1": p1_config,
                "phase2": p2_config,
                "switch_time": 5.0,
                "description": f"{p1_name} -> {p2_name} at 5s",
            })

    # Round 2: Test different switch times with best combos
    for switch_time in [3.0, 4.0, 6.0, 7.0]:
        phased_tests.append({
            "name": f"phased_fast_to_quality_{switch_time}s",
            "phase1": PHASE1_CONFIGS["fast_start"],
            "phase2": PHASE2_CONFIGS["quality_mode"],
            "switch_time": switch_time,
            "description": f"fast_start -> quality_mode at {switch_time}s",
        })

    # Run all phased tests
    for test in phased_tests:
        analyzer.run_phased_configuration(
            config_name=test["name"],
            phase1_config=test["phase1"],
            phase2_config=test["phase2"],
            switch_time_seconds=test["switch_time"],
            description=test["description"],
        )

    # Generate comparison report
    report = analyzer.generate_report()
    print("\n" + report)

    # Save results
    output_dir = Path(__file__).parent / "analysis_results"
    json_path, md_path = analyzer.save_results(output_dir)

    # Find best phased config
    phased_results = {k: v for k, v in analyzer.results.items() if k.startswith("phased_")}
    baseline = analyzer.results.get("baseline_quality_responsive")

    if phased_results and baseline:
        # Find best by combined score: words * confidence
        best_phased = max(
            phased_results.items(),
            key=lambda x: x[1].total_word_count * x[1].avg_confidence
        )

        baseline_score = baseline.total_word_count * baseline.avg_confidence
        best_score = best_phased[1].total_word_count * best_phased[1].avg_confidence

        print(f"\n{'='*60}")
        print("PHASED CONFIG COMPARISON")
        print(f"{'='*60}")
        print(f"Baseline (quality_responsive): {baseline.total_word_count} words, {baseline.avg_confidence:.3f} conf, score={baseline_score:.1f}")
        print(f"Best Phased ({best_phased[0]}): {best_phased[1].total_word_count} words, {best_phased[1].avg_confidence:.3f} conf, score={best_score:.1f}")
        print(f"Improvement: {((best_score/baseline_score)-1)*100:.1f}%")


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run threshold analysis")
    parser.add_argument(
        "--audio",
        type=str,
        default=None,
        help="Path to audio file (default: frontend/public/sample_speech.mp3)",
    )
    parser.add_argument(
        "--chunk-ms",
        type=int,
        default=500,
        help="Chunk duration in milliseconds (default: 500)",
    )
    parser.add_argument(
        "--diarization",
        action="store_true",
        help="Enable speaker diarization",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output directory for results",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Run only this configuration (e.g., 'default', 'low_latency')",
    )

    args = parser.parse_args()

    # Find audio file
    if args.audio:
        audio_path = Path(args.audio)
        if not audio_path.exists():
            print(f"Error: Audio file not found: {audio_path}")
            sys.exit(1)
    else:
        audio_path = find_sample_audio()
        if audio_path is None:
            print("Error: Sample audio not found. Checked:")
            print("  - /app/test_audio/sample_speech.mp3 (Docker)")
            print("  - frontend/public/sample_speech.mp3 (local)")
            print("  - tests/test_audio/sample_speech.mp3 (test dir)")
            sys.exit(1)
        print(f"Found sample audio at: {audio_path}")

    # Initialize analyzer
    analyzer = ThresholdAnalyzer(
        audio_path=audio_path,
        chunk_duration_ms=args.chunk_ms,
        enable_diarization=args.diarization,
    )

    # Run analysis
    if args.config:
        if args.config not in TEST_CONFIGURATIONS:
            print(f"Error: Unknown configuration '{args.config}'")
            print(f"Available: {', '.join(TEST_CONFIGURATIONS.keys())}")
            sys.exit(1)
        cfg = TEST_CONFIGURATIONS[args.config]
        analyzer.run_configuration(
            config_name=args.config,
            config=cfg["config"],
            description=cfg["description"],
        )
    else:
        analyzer.run_all_configurations()

    # Generate report
    report = analyzer.generate_report()
    print("\n" + report)

    # Save results
    output_dir = args.output or str(Path(__file__).parent / "analysis_results")
    analyzer.save_results(output_dir)
