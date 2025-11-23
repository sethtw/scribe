"""Inference pipeline orchestrating VAD, ASR, diarization, and alignment.

This module provides the main InferencePipeline class that coordinates
all processing stages to convert audio to speaker-labeled transcripts.
"""

import logging
import time
from typing import List, Optional
from pathlib import Path

import numpy as np
import numpy.typing as npt

from src.types import AlignedSegment, ModelInfo
from src.config import Config
from src.vad import SileroVAD
from src.asr import WhisperASR
from src.diarization import StreamingDiarizer
from src.alignment import align_transcript_with_speakers, merge_adjacent_segments

logger = logging.getLogger(__name__)


class InferencePipeline:
    """Orchestrates the complete inference pipeline.

    Pipeline stages:
    1. VAD: Filter silence and non-speech
    2. ASR: Transcribe speech to text (Faster-Whisper)
    3. Diarization: Identify speakers (Diart)
    4. Alignment: Match transcripts to speakers
    5. Post-processing: Merge adjacent segments (optional)

    Attributes:
        vad: Voice activity detection module
        asr: Automatic speech recognition module
        diarizer: Speaker diarization module
        config: Configuration object
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        enable_vad: bool = True,
        enable_diarization: bool = True,
    ):
        """Initialize the inference pipeline.

        Args:
            config: Configuration object (None = use global Config)
            enable_vad: Whether to use VAD filtering
            enable_diarization: Whether to enable speaker diarization

        Raises:
            RuntimeError: If model initialization fails
        """
        self.config = config or Config
        self.enable_vad = enable_vad
        self.enable_diarization = enable_diarization

        logger.info("Initializing inference pipeline...")

        # Initialize modules
        try:
            # VAD (optional)
            if self.enable_vad:
                vad_config = self.config.get_vad_config()
                self.vad = SileroVAD(threshold=vad_config["threshold"])
                logger.info("VAD initialized")
            else:
                self.vad = None
                logger.info("VAD disabled")

            # ASR (required)
            whisper_config = self.config.get_whisper_config()
            self.asr = WhisperASR(
                model_size=whisper_config["model_size_or_path"],
                device=whisper_config["device"],
                compute_type=whisper_config["compute_type"],
            )
            logger.info("ASR initialized")

            # Diarization (optional)
            if self.enable_diarization:
                diar_config = self.config.get_diarization_config()
                self.diarizer = StreamingDiarizer(
                    latency=diar_config["latency"],
                    tau=diar_config["tau"],
                )
                logger.info("Diarization initialized")
            else:
                self.diarizer = None
                logger.info("Diarization disabled")

            logger.info("Inference pipeline ready")

        except Exception as e:
            logger.error(f"Pipeline initialization failed: {e}")
            raise RuntimeError(f"Failed to initialize pipeline: {e}") from e

    def process_audio_file(
        self,
        audio_path: str,
        initial_prompt: str = "",
        merge_segments: bool = True,
    ) -> List[AlignedSegment]:
        """Process audio file and return aligned transcript.

        This is the main entry point for Phase 1 (file-based processing).

        Args:
            audio_path: Path to audio file (any format ffmpeg supports)
            initial_prompt: Conditioning prompt for ASR (D&D vocabulary)
            merge_segments: Whether to merge adjacent same-speaker segments

        Returns:
            List of AlignedSegment with speaker-labeled transcripts

        Raises:
            FileNotFoundError: If audio file doesn't exist
            RuntimeError: If processing fails
        """
        audio_path_obj = Path(audio_path)
        if not audio_path_obj.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        logger.info(f"Processing audio file: {audio_path}")
        start_time = time.time()

        try:
            # Stage 1: Transcription
            logger.info("Stage 1: Transcribing audio...")
            transcript_segments = self.asr.transcribe_file(
                audio_path,
                initial_prompt=initial_prompt,
                vad_filter=self.enable_vad,  # Use Whisper's built-in VAD
            )
            logger.info(f"Transcribed {len(transcript_segments)} segments")

            # Stage 2: Diarization (if enabled)
            if self.enable_diarization:
                logger.info("Stage 2: Diarizing audio...")
                # Load audio for diarization
                audio = self._load_audio(audio_path)
                speaker_segments = self.diarizer.process_audio(audio, sample_rate=16000)
                logger.info(f"Detected {len(speaker_segments)} speaker segments")
            else:
                logger.info("Stage 2: Diarization disabled, assigning default speaker")
                speaker_segments = []

            # Stage 3: Alignment
            logger.info("Stage 3: Aligning transcripts with speakers...")
            aligned = align_transcript_with_speakers(
                transcript_segments,
                speaker_segments,
                overlap_threshold=self.config.OVERLAP_THRESHOLD,
            )

            # Stage 4: Post-processing (optional)
            if merge_segments:
                logger.info("Stage 4: Merging adjacent segments...")
                aligned = merge_adjacent_segments(aligned, max_gap=0.5)

            # Performance metrics
            elapsed = time.time() - start_time
            audio_duration = aligned[-1].end if aligned else 0.0
            rtf = elapsed / audio_duration if audio_duration > 0 else 0.0

            logger.info(
                f"Processing complete: {len(aligned)} final segments "
                f"(RTF: {rtf:.3f}, {elapsed:.2f}s for {audio_duration:.2f}s audio)"
            )

            return aligned

        except Exception as e:
            logger.error(f"Audio processing failed: {e}")
            raise RuntimeError(f"Pipeline error: {e}") from e

    def _load_audio(self, audio_path: str) -> npt.NDArray[np.float32]:
        """Load audio file as numpy array.

        Args:
            audio_path: Path to audio file

        Returns:
            Audio samples as float32 mono array at 16kHz

        Raises:
            RuntimeError: If loading fails
        """
        try:
            import librosa

            # Load and resample to 16kHz mono
            audio, _ = librosa.load(audio_path, sr=16000, mono=True)
            return audio.astype(np.float32)

        except ImportError:
            logger.error("librosa not installed. Cannot load audio file.")
            raise RuntimeError(
                "librosa required for audio loading. Install with: pip install librosa"
            )
        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            raise RuntimeError(f"Audio loading error: {e}") from e

    def get_model_info(self) -> dict:
        """Get information about loaded models.

        Returns:
            Dictionary with model configurations
        """
        info = {
            "asr": self.asr.get_model_info().to_dict(),
            "vad_enabled": self.enable_vad,
            "diarization_enabled": self.enable_diarization,
        }

        if self.vad:
            info["vad"] = self.vad.get_stats()

        if self.diarizer:
            info["diarization"] = self.diarizer.get_stats()

        return info

    def reset(self) -> None:
        """Reset pipeline state (for streaming scenarios).

        Clears speaker memory in diarization.
        """
        if self.diarizer:
            self.diarizer.reset_session()
        logger.info("Pipeline reset")
