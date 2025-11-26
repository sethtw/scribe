"""Configuration module for Session Scribe backend.

This module handles device detection (CUDA/CPU), model selection,
and hyperparameter configuration with graceful fallback strategies.
"""

import os
import logging
from typing import Literal, Optional, Tuple, Dict
from pathlib import Path

logger = logging.getLogger(__name__)

# Device Types
DeviceType = Literal["cuda", "cpu"]
ComputeType = Literal["int8", "float16", "float32"]

# Model size options for Whisper
WhisperModelSize = Literal["large-v2", "medium", "small", "base", "tiny", "base.en", "small.en"]


class Config:
    """Global configuration for the inference pipeline."""

    # Paths
    PROJECT_ROOT = Path(__file__).parent.parent
    MODELS_DIR = PROJECT_ROOT / ".cache" / "models"

    # Device Selection
    DEVICE: DeviceType = "cpu"
    COMPUTE_TYPE: ComputeType = "float32"

    # Whisper Configuration (tiny.en for CPU real-time streaming)
    WHISPER_MODEL_SIZE: WhisperModelSize = "tiny.en"
    WHISPER_LANGUAGE: str = "en"
    WHISPER_BEAM_SIZE: int = 5
    WHISPER_BEST_OF: int = 5

    # VAD Configuration
    VAD_THRESHOLD: float = 0.5  # Silero VAD threshold (0.0 - 1.0)
    VAD_MIN_SPEECH_DURATION_MS: int = 250  # Minimum speech duration to process
    VAD_MIN_SILENCE_DURATION_MS: int = 200  # Silence duration to trigger buffer decode

    # Diarization Configuration
    DIARIZATION_LATENCY: float = 2.0  # Latency in seconds for diarization stability
    DIARIZATION_TAU: float = 0.5  # Clustering threshold (lower = more speakers)

    # Alignment Configuration
    OVERLAP_THRESHOLD: float = 0.3  # Min overlap ratio to consider multiple speakers

    # Performance
    BATCH_SIZE: int = 1  # For streaming, always 1
    NUM_WORKERS: int = 1

    @classmethod
    def detect_device(cls) -> Tuple[DeviceType, ComputeType]:
        """Detect available hardware and return optimal device + compute type.

        Returns:
            Tuple of (device, compute_type) with graceful CPU fallback.
        """
        try:
            import torch

            if torch.cuda.is_available():
                gpu_name = torch.cuda.get_device_name(0)
                vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)

                logger.info(f"CUDA detected: {gpu_name} ({vram_gb:.1f}GB VRAM)")

                # Determine compute type based on VRAM
                if vram_gb >= 8.0:
                    # Enough VRAM for large-v2 with INT8
                    cls.WHISPER_MODEL_SIZE = "large-v2"
                    compute_type: ComputeType = "int8"
                elif vram_gb >= 4.0:
                    # Use medium model with INT8
                    cls.WHISPER_MODEL_SIZE = "medium"
                    compute_type = "int8"
                else:
                    # Low VRAM, use small model
                    cls.WHISPER_MODEL_SIZE = "small.en"
                    compute_type = "int8"

                logger.info(f"Selected model: {cls.WHISPER_MODEL_SIZE} ({compute_type})")
                return "cuda", compute_type

        except ImportError:
            logger.warning("PyTorch not installed. Falling back to CPU.")
        except Exception as e:
            logger.warning(f"CUDA detection failed: {e}. Falling back to CPU.")

        # CPU fallback - use tiny.en for real-time streaming performance
        logger.info("Running on CPU. Using tiny.en model for real-time streaming.")
        cls.WHISPER_MODEL_SIZE = "tiny.en"  # tiny.en is 3x faster than base.en on CPU
        return "cpu", "float32"

    @classmethod
    def initialize(cls, force_cpu: bool = False) -> None:
        """Initialize configuration with device detection.

        Args:
            force_cpu: If True, force CPU usage even if CUDA is available
        """
        if force_cpu:
            cls.DEVICE = "cpu"
            cls.COMPUTE_TYPE = "float32"
            cls.WHISPER_MODEL_SIZE = "tiny.en"
            logger.info("Forced CPU mode enabled (using tiny.en for real-time streaming)")
        else:
            cls.DEVICE, cls.COMPUTE_TYPE = cls.detect_device()

        # Create models directory if it doesn't exist
        cls.MODELS_DIR.mkdir(parents=True, exist_ok=True)

        logger.info(f"Configuration initialized:")
        logger.info(f"  Device: {cls.DEVICE}")
        logger.info(f"  Compute Type: {cls.COMPUTE_TYPE}")
        logger.info(f"  Whisper Model: {cls.WHISPER_MODEL_SIZE}")
        logger.info(f"  Models Directory: {cls.MODELS_DIR}")

    @classmethod
    def get_whisper_config(cls) -> Dict[str, any]:
        """Get configuration dict for Faster-Whisper model initialization."""
        return {
            "model_size_or_path": cls.WHISPER_MODEL_SIZE,
            "device": cls.DEVICE,
            "compute_type": cls.COMPUTE_TYPE,
            "download_root": str(cls.MODELS_DIR / "whisper"),
            "num_workers": cls.NUM_WORKERS,
        }

    @classmethod
    def get_vad_config(cls) -> Dict[str, any]:
        """Get configuration dict for VAD initialization."""
        return {
            "threshold": cls.VAD_THRESHOLD,
            "min_speech_duration_ms": cls.VAD_MIN_SPEECH_DURATION_MS,
            "min_silence_duration_ms": cls.VAD_MIN_SILENCE_DURATION_MS,
        }

    @classmethod
    def get_diarization_config(cls) -> Dict[str, any]:
        """Get configuration dict for Diart diarization."""
        return {
            "latency": cls.DIARIZATION_LATENCY,
            "tau": cls.DIARIZATION_TAU,
        }

    @classmethod
    def override_from_env(cls) -> None:
        """Override configuration from environment variables.

        Useful for Docker deployments or CI/CD.
        """
        if model := os.getenv("WHISPER_MODEL"):
            cls.WHISPER_MODEL_SIZE = model  # type: ignore
            logger.info(f"Overriding Whisper model from env: {model}")

        if device := os.getenv("DEVICE"):
            cls.DEVICE = device  # type: ignore
            logger.info(f"Overriding device from env: {device}")

        if vad_threshold := os.getenv("VAD_THRESHOLD"):
            cls.VAD_THRESHOLD = float(vad_threshold)
            logger.info(f"Overriding VAD threshold from env: {vad_threshold}")


# Initialize on module import
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
