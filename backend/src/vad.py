"""Voice Activity Detection (VAD) module using Silero VAD.

This module wraps the Silero VAD model to filter out silence and non-speech
audio before feeding to the ASR engine, improving efficiency and accuracy.
"""

import logging
from typing import List, Tuple

import numpy as np
import numpy.typing as npt
import torch

logger = logging.getLogger(__name__)


class SileroVAD:
    """Wrapper for Silero Voice Activity Detection model.

    Silero VAD is a lightweight, pre-trained model that classifies audio
    as speech or non-speech. RTF ~0.004 on CPU (extremely fast).

    Attributes:
        threshold: Confidence threshold for speech detection (0.0 - 1.0)
        model: Loaded Silero VAD model
        sample_rate: Expected sample rate (Silero requires 16kHz)
    """

    def __init__(self, threshold: float = 0.5, sample_rate: int = 16000):
        """Initialize Silero VAD.

        Args:
            threshold: Speech detection threshold (0.0 - 1.0). Higher = stricter.
            sample_rate: Audio sample rate in Hz (must be 16000 for Silero)

        Raises:
            ValueError: If threshold is not in [0, 1] or sample_rate != 16000
        """
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"threshold must be in [0, 1], got {threshold}")
        if sample_rate != 16000:
            raise ValueError(f"Silero VAD requires 16kHz sample rate, got {sample_rate}")

        self.threshold = threshold
        self.sample_rate = sample_rate

        # Load Silero VAD model from torch hub
        logger.info("Loading Silero VAD model from torch.hub...")
        try:
            self.model, utils = torch.hub.load(
                repo_or_dir="snakers4/silero-vad",
                model="silero_vad",
                force_reload=False,
                onnx=False,
            )
            self.model.eval()

            # Extract utility functions
            (self.get_speech_timestamps, _, _, _, _) = utils

            logger.info("Silero VAD loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Silero VAD: {e}")
            raise

    def is_silence(
        self,
        audio: npt.NDArray[np.float32],
        min_speech_duration_ms: int = 250,
    ) -> bool:
        """Check if audio chunk is predominantly silence/non-speech.

        Args:
            audio: Audio samples (float32, mono, 16kHz)
            min_speech_duration_ms: Minimum speech duration to consider as speech

        Returns:
            True if audio is silence/non-speech, False if speech detected

        Raises:
            ValueError: If audio is empty or wrong dtype
        """
        self._validate_audio(audio)

        # Convert to torch tensor
        audio_tensor = torch.from_numpy(audio)

        # Get speech timestamps
        try:
            speech_timestamps = self.get_speech_timestamps(
                audio_tensor,
                self.model,
                threshold=self.threshold,
                sampling_rate=self.sample_rate,
                min_speech_duration_ms=min_speech_duration_ms,
                return_seconds=False,  # Return sample indices
            )
        except Exception as e:
            logger.warning(f"VAD detection failed: {e}. Assuming silence.")
            return True

        # If no speech segments detected, it's silence
        return len(speech_timestamps) == 0

    def detect_speech(
        self,
        audio: npt.NDArray[np.float32],
        sample_rate: int = 16000,
        min_speech_duration_ms: int = 250,
        min_silence_duration_ms: int = 100,
    ) -> List[Tuple[float, float]]:
        """Detect speech segments in audio with timestamps.

        Args:
            audio: Audio samples (float32, mono)
            sample_rate: Sample rate in Hz
            min_speech_duration_ms: Minimum speech segment duration
            min_silence_duration_ms: Minimum silence duration between segments

        Returns:
            List of (start_time, end_time) tuples in seconds

        Raises:
            ValueError: If audio is empty or wrong dtype
        """
        self._validate_audio(audio)

        if sample_rate != self.sample_rate:
            raise ValueError(
                f"Sample rate mismatch: expected {self.sample_rate}, got {sample_rate}"
            )

        # Convert to torch tensor
        audio_tensor = torch.from_numpy(audio)

        # Get speech timestamps
        try:
            speech_timestamps = self.get_speech_timestamps(
                audio_tensor,
                self.model,
                threshold=self.threshold,
                sampling_rate=sample_rate,
                min_speech_duration_ms=min_speech_duration_ms,
                min_silence_duration_ms=min_silence_duration_ms,
                return_seconds=False,  # Get sample indices
            )
        except Exception as e:
            logger.error(f"VAD detection failed: {e}")
            return []

        # Convert sample indices to seconds
        segments = []
        for ts in speech_timestamps:
            start_sec = ts["start"] / sample_rate
            end_sec = ts["end"] / sample_rate
            segments.append((start_sec, end_sec))

        logger.debug(f"Detected {len(segments)} speech segments")
        return segments

    def _validate_audio(self, audio: npt.NDArray[np.float32]) -> None:
        """Validate audio data format.

        Args:
            audio: Audio samples to validate

        Raises:
            ValueError: If audio is invalid
        """
        if len(audio) == 0:
            raise ValueError("Audio data cannot be empty")
        if audio.dtype != np.float32:
            raise ValueError(f"Audio data must be float32, got {audio.dtype}")

    def reset(self) -> None:
        """Reset VAD state (for streaming scenarios).

        Note: Silero VAD is stateless, so this is a no-op.
        Included for API compatibility with other VAD implementations.
        """
        pass

    def set_threshold(self, threshold: float) -> "SileroVAD":
        """Update the speech detection threshold at runtime.

        Allows adjusting sensitivity without reinitializing the model.

        Args:
            threshold: New threshold value (0.0 - 1.0). Higher = stricter.

        Returns:
            Self for method chaining

        Raises:
            ValueError: If threshold is not in [0, 1]
        """
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"threshold must be in [0, 1], got {threshold}")

        old_threshold = self.threshold
        self.threshold = threshold
        logger.info(f"VAD threshold updated: {old_threshold} -> {threshold}")

        return self

    def get_stats(self) -> dict:
        """Get VAD configuration stats.

        Returns:
            Dictionary with VAD configuration
        """
        return {
            "model": "silero-vad",
            "threshold": self.threshold,
            "sample_rate": self.sample_rate,
        }
