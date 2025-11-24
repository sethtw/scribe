"""Inference pipeline orchestrating VAD, ASR, diarization, and alignment.

This module provides the main InferencePipeline class that coordinates
all processing stages to convert audio to speaker-labeled transcripts.
"""

import base64
import logging
import time
from collections import deque
from typing import List, Optional, Literal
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

            # Streaming state (Phase 3)
            self.stream_buffer: deque[bytes] = deque()
            self.stream_buffer_size: int = 0  # Bytes
            self.max_buffer_seconds: int = 10  # Maximum buffer duration
            self.session_time_seconds: float = 0.0  # Total session time
            self.processing_threshold_seconds: float = 3.0  # Min audio before processing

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

    def process_audio_stream(
        self,
        audio_chunk: bytes | str,
        encoding: Literal["raw", "base64"] = "raw",
        initial_prompt: str = "",
    ) -> List[AlignedSegment]:
        """Process streaming audio chunk and return transcript segments.

        This method accumulates audio chunks in a ring buffer and processes
        them incrementally when sufficient audio is available.

        Args:
            audio_chunk: Audio data (bytes or base64 string)
            encoding: "raw" for bytes, "base64" for base64-encoded string
            initial_prompt: Conditioning prompt for ASR (D&D vocabulary)

        Returns:
            List of AlignedSegment (may be empty if insufficient audio)

        Raises:
            ValueError: If encoding is invalid or audio data is malformed
        """
        # Decode audio if base64
        if encoding == "base64":
            if isinstance(audio_chunk, str):
                try:
                    audio_bytes = base64.b64decode(audio_chunk)
                except Exception as e:
                    raise ValueError(f"Invalid base64 audio data: {e}") from e
            else:
                raise ValueError("Base64 encoding requires string input")
        elif encoding == "raw":
            if isinstance(audio_chunk, bytes):
                audio_bytes = audio_chunk
            else:
                raise ValueError("Raw encoding requires bytes input")
        else:
            raise ValueError(f"Unknown encoding: {encoding}")

        # Add to ring buffer
        self.stream_buffer.append(audio_bytes)
        self.stream_buffer_size += len(audio_bytes)

        # Update session time (assume 16kHz, 16-bit PCM)
        samples = len(audio_bytes) // 2  # 16-bit = 2 bytes per sample
        duration_seconds = samples / 16000
        self.session_time_seconds += duration_seconds

        # Enforce maximum buffer size (drop oldest chunks)
        max_buffer_bytes = self.max_buffer_seconds * 16000 * 2
        while self.stream_buffer_size > max_buffer_bytes:
            if self.stream_buffer:
                oldest_chunk = self.stream_buffer.popleft()
                self.stream_buffer_size -= len(oldest_chunk)
                logger.debug("Dropped oldest chunk from buffer (overflow)")

        # Check if we have enough audio to process
        buffer_duration = self.stream_buffer_size / (16000 * 2)
        if buffer_duration < self.processing_threshold_seconds:
            logger.debug(f"Buffer duration {buffer_duration:.2f}s < threshold {self.processing_threshold_seconds}s, accumulating...")
            return []  # Not enough audio yet

        # Combine buffered chunks into numpy array
        try:
            combined_bytes = b"".join(self.stream_buffer)
            audio_array = np.frombuffer(combined_bytes, dtype=np.int16)
            audio_float = audio_array.astype(np.float32) / 32768.0  # Normalize to [-1, 1]

            logger.debug(f"Processing {len(audio_float)/16000:.2f}s of buffered audio")

        except Exception as e:
            logger.error(f"Failed to convert audio buffer: {e}")
            return []

        # Check for voice activity (if VAD enabled)
        if self.vad is not None:
            is_silence = self.vad.is_silence(audio_float)
            if is_silence:
                logger.debug("No speech detected in buffer, skipping processing")
                # Clear buffer to avoid reprocessing silence
                self.stream_buffer.clear()
                self.stream_buffer_size = 0
                return []

        # Stage 1: Transcription
        try:
            transcript_segments = self.asr.transcribe(
                audio_float,
                initial_prompt=initial_prompt,
            )

            if not transcript_segments:
                logger.debug("ASR returned no segments")
                self.stream_buffer.clear()
                self.stream_buffer_size = 0
                return []

            logger.debug(f"ASR transcribed {len(transcript_segments)} segments")

        except Exception as e:
            logger.error(f"ASR transcription failed: {e}")
            self.stream_buffer.clear()
            self.stream_buffer_size = 0
            return []

        # Stage 2: Diarization (if enabled)
        if self.enable_diarization and self.diarizer is not None:
            try:
                speaker_segments = self.diarizer.process_chunk(
                    audio_float,
                    sample_rate=16000,
                )
                logger.debug(f"Diarizer detected {len(speaker_segments)} speaker segments")

            except Exception as e:
                logger.error(f"Diarization failed: {e}")
                speaker_segments = []
        else:
            speaker_segments = []

        # Stage 3: Alignment
        try:
            aligned = align_transcript_with_speakers(
                transcript_segments,
                speaker_segments,
                overlap_threshold=self.config.OVERLAP_THRESHOLD,
            )

            logger.info(f"Processed streaming audio: {len(aligned)} aligned segments")

        except Exception as e:
            logger.error(f"Alignment failed: {e}")
            aligned = []

        # Clear buffer after processing (keep last 2 seconds for context)
        context_bytes = 16000 * 2 * 2  # 2 seconds at 16kHz, 16-bit
        if self.stream_buffer_size > context_bytes:
            # Keep last 2 seconds
            while self.stream_buffer_size > context_bytes:
                if self.stream_buffer:
                    old_chunk = self.stream_buffer.popleft()
                    self.stream_buffer_size -= len(old_chunk)

        return aligned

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

        Clears speaker memory in diarization and streaming buffer.
        """
        if self.diarizer:
            self.diarizer.reset_session()

        # Clear streaming state
        self.stream_buffer.clear()
        self.stream_buffer_size = 0
        self.session_time_seconds = 0.0

        logger.info("Pipeline reset")
