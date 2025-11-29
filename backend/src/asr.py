"""Automatic Speech Recognition (ASR) module using Faster-Whisper.

This module wraps Faster-Whisper (CTranslate2-optimized Whisper) for
high-efficiency transcription with INT8 quantization support.
"""

import logging
from typing import List, Optional

import numpy as np
import numpy.typing as npt
from faster_whisper import WhisperModel

from src.types import ModelInfo, TranscriptSegment, WordTimestamp

logger = logging.getLogger(__name__)


class WhisperASR:
    """Wrapper for Faster-Whisper ASR model.

    Faster-Whisper uses CTranslate2 for 2-4x speedup over vanilla Whisper
    and supports INT8 quantization to reduce VRAM from ~10GB to ~3GB.

    Attributes:
        model: Loaded Faster-Whisper model
        model_size: Model size (tiny, base, small, medium, large-v2)
        device: Device type ("cuda" or "cpu")
        compute_type: Quantization type ("int8", "float16", "float32")
        language: Language code (e.g., "en" for English)
    """

    def __init__(
        self,
        model_size: str = "base.en",
        device: str = "cpu",
        compute_type: str = "float32",
        language: str = "en",
        download_root: Optional[str] = None,
    ):
        """Initialize Faster-Whisper model.

        Args:
            model_size: Model size (tiny, base, small, medium, large-v2, *.en variants)
            device: Device to use ("cuda" or "cpu")
            compute_type: Compute type ("int8", "float16", "float32")
            language: Language code for transcription
            download_root: Directory to cache models (None = default cache)

        Raises:
            RuntimeError: If model fails to load
        """
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.language = language

        logger.info(f"Loading Faster-Whisper model: {model_size} ({device}/{compute_type})")

        try:
            self.model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                download_root=download_root,
            )
            logger.info("Faster-Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Faster-Whisper: {e}")
            raise RuntimeError(f"Failed to load ASR model: {e}") from e

    def transcribe(
        self,
        audio: npt.NDArray[np.float32],
        initial_prompt: str = "",
        vad_filter: bool = False,
        beam_size: int = 5,
        word_timestamps: bool = True,
    ) -> List[TranscriptSegment]:
        """Transcribe audio to text with timestamps.

        Args:
            audio: Audio samples (float32, mono, 16kHz)
            initial_prompt: Conditioning prompt for vocabulary priming
            vad_filter: Enable VAD filtering to skip silence
            beam_size: Beam search size (higher = more accurate, slower)
            word_timestamps: Enable word-level timestamps (recommended)

        Returns:
            List of TranscriptSegment with text, timestamps, and word-level data

        Raises:
            ValueError: If audio format is invalid
        """
        # Validate audio
        if len(audio) == 0:
            logger.warning("Empty audio provided, returning empty transcript")
            return []

        if audio.dtype != np.float32:
            raise ValueError(f"Audio must be float32, got {audio.dtype}")

        # Prepare transcription parameters with optimizations from best practices
        # Anti-hallucination tuning (2025-11-27):
        # - compression_ratio_threshold: 2.4 → 1.8 (reject repetitive output more aggressively)
        # - log_prob_threshold: -1.0 → -0.7 (reject low-confidence segments earlier)
        # - no_speech_threshold: 0.6 → 0.65 (stricter silence detection)
        kwargs = {
            "beam_size": beam_size,
            "language": self.language,
            # Optimization parameters for streaming quality
            "word_timestamps": word_timestamps,
            "temperature": 0.0,  # Deterministic output, reduces hallucinations
            "compression_ratio_threshold": 1.8,  # Filter hallucinated repetitions (stricter)
            "log_prob_threshold": -0.7,  # Skip low confidence segments (stricter)
            "no_speech_threshold": 0.65,  # Confidence cutoff for no-speech (stricter)
            "condition_on_previous_text": True,  # Context continuity
        }

        if initial_prompt:
            kwargs["initial_prompt"] = initial_prompt
            logger.debug(f"Using initial prompt: {initial_prompt[:50]}...")

        if vad_filter:
            kwargs["vad_filter"] = True
            logger.debug("VAD filtering enabled")

        # Transcribe
        try:
            segments_iter, info = self.model.transcribe(audio, **kwargs)

            # Convert iterator to list of TranscriptSegment with word-level data
            segments = []
            for seg in segments_iter:
                # Extract word-level timestamps if available
                words_tuple = ()
                if word_timestamps and hasattr(seg, "words") and seg.words:
                    words_tuple = tuple(
                        WordTimestamp(
                            word=w.word.strip(),
                            start=w.start,
                            end=w.end,
                            probability=w.probability,
                        )
                        for w in seg.words
                        if w.word.strip()  # Skip empty words
                    )

                transcript_seg = TranscriptSegment(
                    start=seg.start,
                    end=seg.end,
                    text=seg.text.strip(),
                    confidence=self._calculate_confidence(seg),
                    words=words_tuple,
                )
                segments.append(transcript_seg)

            logger.info(
                f"Transcribed {len(segments)} segments "
                f"(detected language: {info.language}, "
                f"probability: {info.language_probability:.2f})"
            )

            return segments

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise RuntimeError(f"Transcription error: {e}") from e

    def _calculate_confidence(self, segment) -> float:
        """Calculate confidence score from Whisper segment.

        Faster-Whisper doesn't directly expose per-segment confidence,
        but we can use avg_logprob as a proxy.

        Args:
            segment: Whisper segment object

        Returns:
            Confidence score in [0, 1]
        """
        # avg_logprob is typically in range [-1, 0]
        # Convert to [0, 1] using exponential
        if hasattr(segment, "avg_logprob"):
            # Clamp to reasonable range and normalize
            log_prob = max(segment.avg_logprob, -5.0)  # Clamp minimum
            confidence = np.exp(log_prob)
            return float(np.clip(confidence, 0.0, 1.0))
        else:
            # Fallback: use no_speech_prob if available
            if hasattr(segment, "no_speech_prob"):
                return float(1.0 - segment.no_speech_prob)
            return 1.0  # Default to high confidence

    def get_model_info(self) -> ModelInfo:
        """Get information about the loaded model.

        Returns:
            ModelInfo with model configuration
        """
        vram_mb = None
        if self.device == "cuda":
            try:
                import torch
                vram_mb = torch.cuda.memory_allocated() / (1024**2)
            except Exception:
                pass

        return ModelInfo(
            name=self.model_size,
            device=self.device,
            compute_type=self.compute_type,
            vram_usage_mb=vram_mb,
        )

    def transcribe_file(
        self,
        audio_path: str,
        initial_prompt: str = "",
        vad_filter: bool = True,
        word_timestamps: bool = True,
    ) -> List[TranscriptSegment]:
        """Transcribe audio file directly (convenience method).

        Args:
            audio_path: Path to audio file (any format supported by ffmpeg)
            initial_prompt: Conditioning prompt
            vad_filter: Enable VAD filtering
            word_timestamps: Enable word-level timestamps

        Returns:
            List of TranscriptSegment with word-level data
        """
        logger.info(f"Transcribing file: {audio_path}")

        # Faster-Whisper can transcribe files directly with optimizations
        # Anti-hallucination tuning - same as transcribe()
        kwargs = {
            "beam_size": 5,
            "language": self.language,
            "word_timestamps": word_timestamps,
            "temperature": 0.0,
            "compression_ratio_threshold": 1.8,  # Stricter
            "log_prob_threshold": -0.7,  # Stricter
            "no_speech_threshold": 0.65,  # Stricter
            "condition_on_previous_text": True,
        }

        if initial_prompt:
            kwargs["initial_prompt"] = initial_prompt

        if vad_filter:
            kwargs["vad_filter"] = True

        try:
            segments_iter, info = self.model.transcribe(audio_path, **kwargs)

            segments = []
            for seg in segments_iter:
                # Extract word-level timestamps if available
                words_tuple = ()
                if word_timestamps and hasattr(seg, "words") and seg.words:
                    words_tuple = tuple(
                        WordTimestamp(
                            word=w.word.strip(),
                            start=w.start,
                            end=w.end,
                            probability=w.probability,
                        )
                        for w in seg.words
                        if w.word.strip()
                    )

                transcript_seg = TranscriptSegment(
                    start=seg.start,
                    end=seg.end,
                    text=seg.text.strip(),
                    confidence=self._calculate_confidence(seg),
                    words=words_tuple,
                )
                segments.append(transcript_seg)

            logger.info(f"Transcribed {len(segments)} segments from file")
            return segments

        except Exception as e:
            logger.error(f"File transcription failed: {e}")
            raise RuntimeError(f"Failed to transcribe file: {e}") from e
