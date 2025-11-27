"""Inference pipeline orchestrating VAD, ASR, diarization, and alignment.

This module provides the main InferencePipeline class that coordinates
all processing stages to convert audio to speaker-labeled transcripts.
"""

import base64
import logging
import time
from collections import Counter
from typing import List, Optional, Literal, Dict, Any, Union
from pathlib import Path

import numpy as np
import numpy.typing as npt

from src.types import AlignedSegment, ModelInfo, PipelineConfig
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

            # Streaming state (Phase 3) - VAD-gated with frame tracking
            # Audio buffer stores float32 samples for direct VAD/ASR use
            self.audio_buffer: npt.NDArray[np.float32] = np.array([], dtype=np.float32)
            self.max_buffer_samples: int = 30 * 16000  # 30 seconds max buffer

            # Frame tracking - absolute sample positions prevent re-transcription
            self.session_sample_count: int = 0  # Total samples received in session
            self.last_transcribed_sample: int = 0  # Last sample that was transcribed
            self.buffer_start_sample: int = 0  # Session sample index where buffer starts

            # VAD-based speech detection state
            self.in_speech: bool = False  # Currently detecting speech
            self.speech_start_sample: int = 0  # Sample index where current speech started
            self.silence_duration: float = 0.0  # Accumulated silence duration
            self.min_silence_to_segment: float = 0.3  # Seconds of silence to end segment (faster response)
            self.min_speech_duration: float = 0.5  # Minimum speech length to transcribe
            self.max_segment_duration: float = 5.0  # Force transcription after 5 seconds (shorter for responsive UI)
            self.inactivity_timeout: float = 3.0  # Flush pending audio after 3s of no speech
            self.last_speech_time: float = 0.0  # Session time when speech was last detected

            # Interim update tracking (for responsive UI during speech)
            self.last_interim_time: float = 0.0  # Session time of last interim transcription
            self.interim_interval: float = 1.5  # Seconds between interim updates during speech
            self.max_interim_duration: float = 3.0  # Cap interim transcription to last 3 seconds

            # Session tracking
            self.session_time_seconds: float = 0.0

            logger.info("Inference pipeline ready")

        except Exception as e:
            logger.error(f"Pipeline initialization failed: {e}")
            raise RuntimeError(f"Failed to initialize pipeline: {e}") from e

    # Compatibility properties for tests
    @property
    def stream_buffer_size(self) -> int:
        """Return buffer size in bytes (for test compatibility)."""
        return len(self.audio_buffer) * 2  # float32 samples → 16-bit bytes equivalent

    @property
    def max_buffer_seconds(self) -> int:
        """Return max buffer duration in seconds (for test compatibility)."""
        return self.max_buffer_samples // 16000

    @property
    def stream_buffer(self) -> npt.NDArray[np.float32]:
        """Return audio buffer (for test compatibility)."""
        return self.audio_buffer

    @property
    def processing_threshold_seconds(self) -> float:
        """Return min speech duration threshold (for test compatibility)."""
        return self.min_speech_duration

    @processing_threshold_seconds.setter
    def processing_threshold_seconds(self, value: float) -> None:
        """Set min speech duration threshold (for test compatibility)."""
        self.min_speech_duration = value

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
        """Process streaming audio using VAD-gated segmentation.

        Uses Voice Activity Detection to identify complete speech segments,
        then transcribes only when speech ends (silence detected). Each audio
        frame is tracked to prevent re-transcription.

        Args:
            audio_chunk: Audio data (bytes or base64 string)
            encoding: "raw" for bytes, "base64" for base64-encoded string
            initial_prompt: Conditioning prompt for ASR (D&D vocabulary)

        Returns:
            List of AlignedSegment (empty until speech segment completes)

        Raises:
            ValueError: If encoding is invalid or audio data is malformed
        """
        # Decode audio chunk to bytes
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

        # Convert bytes to float32 samples (16-bit PCM → normalized float)
        try:
            audio_int16 = np.frombuffer(audio_bytes, dtype=np.int16)
            audio_float = audio_int16.astype(np.float32) / 32768.0
        except Exception as e:
            logger.error(f"Failed to convert audio chunk: {e}")
            return []

        num_samples = len(audio_float)
        chunk_duration = num_samples / 16000

        # Update session tracking
        self.session_sample_count += num_samples
        self.session_time_seconds += chunk_duration

        # Append to buffer
        self.audio_buffer = np.concatenate([self.audio_buffer, audio_float])

        # Enforce max buffer size (drop oldest samples, update tracking)
        if len(self.audio_buffer) > self.max_buffer_samples:
            excess = len(self.audio_buffer) - self.max_buffer_samples
            self.audio_buffer = self.audio_buffer[excess:]
            self.buffer_start_sample += excess
            # If we dropped samples we haven't transcribed, update tracking
            if self.last_transcribed_sample < self.buffer_start_sample:
                self.last_transcribed_sample = self.buffer_start_sample
            logger.debug(f"Buffer overflow: dropped {excess} samples")

        # Run VAD on recent audio to detect speech/silence
        segments_to_return: List[AlignedSegment] = []

        if self.vad is not None and len(self.audio_buffer) >= 8000:  # Need 0.5s min
            # Check VAD on the new chunk
            is_silence = self.vad.is_silence(audio_float, min_speech_duration_ms=100)

            if not is_silence:
                # Speech detected
                self.last_speech_time = self.session_time_seconds
                if not self.in_speech:
                    # Speech just started
                    self.in_speech = True
                    self.speech_start_sample = self.session_sample_count - num_samples
                    logger.debug(f"Speech started at sample {self.speech_start_sample}")
                self.silence_duration = 0.0
            else:
                # Silence detected
                self.silence_duration += chunk_duration

                if self.in_speech:
                    # Check if silence is long enough to end segment
                    speech_duration = (self.session_sample_count - self.speech_start_sample) / 16000

                    if self.silence_duration >= self.min_silence_to_segment:
                        # End of speech segment - transcribe it
                        logger.debug(f"Speech ended: {speech_duration:.2f}s speech, {self.silence_duration:.2f}s silence")

                        if speech_duration >= self.min_speech_duration:
                            segments_to_return = self._transcribe_speech_segment(initial_prompt)

                        # Reset speech state
                        self.in_speech = False
                        self.speech_start_sample = 0
                        self.silence_duration = 0.0

            # During active speech, send periodic interim updates for responsive UI
            if self.in_speech and not segments_to_return:
                speech_duration = (self.session_sample_count - self.speech_start_sample) / 16000
                time_since_interim = self.session_time_seconds - self.last_interim_time

                # Send interim update if enough time passed and speech is long enough
                if time_since_interim >= self.interim_interval and speech_duration >= 1.0:
                    logger.info(f"Sending interim update: {speech_duration:.2f}s speech, {time_since_interim:.2f}s since last")
                    # For interim, transcribe from speech start (not last_transcribed)
                    interim_segments = self._transcribe_interim(initial_prompt)
                    if interim_segments:
                        # Filter out hallucinations from interim segments
                        interim_segments = [
                            seg for seg in interim_segments
                            if not self._detect_repetition(seg.text)
                        ]
                        if interim_segments:
                            segments_to_return = interim_segments
                            self.last_interim_time = self.session_time_seconds

            # Force transcription if segment is too long (max 10 seconds)
            if self.in_speech:
                speech_duration = (self.session_sample_count - self.speech_start_sample) / 16000
                if speech_duration >= self.max_segment_duration:
                    logger.info(f"Forcing transcription: segment reached {speech_duration:.2f}s")
                    segments_to_return = self._transcribe_speech_segment(initial_prompt)
                    # Keep tracking speech (don't reset in_speech)
                    self.speech_start_sample = self.session_sample_count
                    self.last_interim_time = self.session_time_seconds

            # Inactivity timeout: flush pending audio after N seconds of no speech
            # BUT only if there's actually speech in the pending buffer (avoid hallucinations)
            if not self.in_speech and self.last_speech_time > 0:
                time_since_speech = self.session_time_seconds - self.last_speech_time
                pending_samples = self.session_sample_count - self.last_transcribed_sample
                pending_duration = pending_samples / 16000

                if time_since_speech >= self.inactivity_timeout and pending_duration >= self.min_speech_duration:
                    # CRITICAL: Verify there's actual speech in pending audio before transcribing
                    # This prevents hallucinations when silence accumulates in the buffer
                    start_idx = max(0, self.last_transcribed_sample - self.buffer_start_sample)
                    end_idx = len(self.audio_buffer)

                    if start_idx < end_idx:
                        pending_audio = self.audio_buffer[start_idx:end_idx]
                        has_speech = not self.vad.is_silence(pending_audio, min_speech_duration_ms=100)

                        if has_speech:
                            logger.info(f"Inactivity timeout: {time_since_speech:.1f}s since speech, flushing {pending_duration:.2f}s (speech detected)")
                            segments_to_return = self._transcribe_speech_segment(initial_prompt)
                        else:
                            logger.debug(f"Inactivity timeout: skipping transcription (no speech in {pending_duration:.2f}s of pending audio)")
                            # Update tracking to skip this silence
                            self.last_transcribed_sample = self.buffer_start_sample + end_idx

                    self.last_speech_time = 0.0  # Reset to avoid repeated flush

        return segments_to_return

    def _transcribe_speech_segment(
        self, initial_prompt: str = "", is_final: bool = True
    ) -> List[AlignedSegment]:
        """Transcribe the current speech segment in the buffer.

        Only transcribes audio that hasn't been transcribed before (frame tracking).

        Args:
            initial_prompt: Conditioning prompt for ASR
            is_final: True for finalized segments, False for interim updates

        Returns:
            List of aligned segments from transcription
        """
        # Calculate which samples to transcribe (only new ones)
        buffer_end_sample = self.buffer_start_sample + len(self.audio_buffer)

        # Start from last transcribed sample (avoid re-transcription)
        start_sample = max(self.last_transcribed_sample, self.buffer_start_sample)
        start_idx = start_sample - self.buffer_start_sample
        end_idx = len(self.audio_buffer)

        if start_idx >= end_idx:
            logger.debug("No new audio to transcribe")
            return []

        # Extract audio segment to transcribe
        audio_to_transcribe = self.audio_buffer[start_idx:end_idx]
        segment_duration = len(audio_to_transcribe) / 16000

        if segment_duration < self.min_speech_duration:
            logger.debug(f"Segment too short: {segment_duration:.2f}s")
            return []

        logger.info(f"Transcribing {segment_duration:.2f}s of audio (samples {start_sample}-{buffer_end_sample})")

        # Calculate timestamp offset relative to session start
        time_offset = start_sample / 16000

        # Stage 1: Transcription
        try:
            transcript_segments = self.asr.transcribe(
                audio_to_transcribe,
                initial_prompt=initial_prompt,
            )

            if not transcript_segments:
                logger.debug("ASR returned no segments")
                # Still update tracking to avoid re-attempting
                self.last_transcribed_sample = buffer_end_sample
                return []

            logger.debug(f"ASR transcribed {len(transcript_segments)} segments")

        except Exception as e:
            logger.error(f"ASR transcription failed: {e}")
            return []

        # Stage 2: Diarization (if enabled)
        if self.enable_diarization and self.diarizer is not None:
            try:
                speaker_segments = self.diarizer.process_chunk(
                    audio_to_transcribe,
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
        except Exception as e:
            logger.error(f"Alignment failed: {e}")
            aligned = []

        # Clamp and adjust timestamps to be relative to session start
        # Whisper sometimes produces timestamps beyond audio duration - clamp to prevent false overlaps
        max_segment_end = segment_duration  # Maximum valid end time for this chunk
        aligned = [
            AlignedSegment(
                start=time_offset + max(0, seg.start),
                end=time_offset + min(seg.end, max_segment_end),
                text=seg.text,
                speaker_id=seg.speaker_id,
                confidence=seg.confidence,
                is_final=is_final,
            )
            for seg in aligned
        ]

        # Update frame tracking - mark these samples as transcribed
        self.last_transcribed_sample = buffer_end_sample

        # Clear transcribed audio from buffer (keep small context)
        context_samples = int(0.2 * 16000)  # 200ms context
        if len(self.audio_buffer) > context_samples:
            samples_to_remove = len(self.audio_buffer) - context_samples
            self.audio_buffer = self.audio_buffer[samples_to_remove:]
            self.buffer_start_sample += samples_to_remove

        logger.info(f"Transcribed segment: {len(aligned)} aligned segments")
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

        Clears speaker memory in diarization, audio buffer, and frame tracking.
        """
        if self.diarizer:
            self.diarizer.reset_session()

        # Clear audio buffer
        self.audio_buffer = np.array([], dtype=np.float32)

        # Reset frame tracking
        self.session_sample_count = 0
        self.last_transcribed_sample = 0
        self.buffer_start_sample = 0

        # Reset VAD state
        self.in_speech = False
        self.speech_start_sample = 0
        self.silence_duration = 0.0
        self.last_speech_time = 0.0

        # Reset session time
        self.session_time_seconds = 0.0

        # Reset interim tracking
        self.last_interim_time = 0.0

        logger.info("Pipeline reset")

    def configure(
        self, config: Union[PipelineConfig, Dict[str, Any]]
    ) -> "InferencePipeline":
        """Configure pipeline parameters at runtime.

        Allows adjusting VAD threshold, timing parameters, and other settings
        without reinitializing the pipeline. Changes take effect immediately.

        Args:
            config: PipelineConfig instance or dictionary with config values

        Returns:
            Self for method chaining

        Note:
            Dictionary values are validated when converted to PipelineConfig.
        """
        # Convert dict to PipelineConfig if needed
        if isinstance(config, dict):
            config = PipelineConfig.from_dict(config)

        logger.info("Applying pipeline configuration...")

        # VAD configuration
        if self.vad is not None and self.enable_vad:
            self.vad.set_threshold(config.vad_threshold)
            logger.debug(f"VAD threshold: {config.vad_threshold}")

        # Timing configuration
        self.min_silence_to_segment = config.min_silence_to_segment
        self.min_speech_duration = config.min_speech_duration
        self.max_segment_duration = config.max_segment_duration
        logger.debug(
            f"Timing: min_silence={config.min_silence_to_segment}s, "
            f"min_speech={config.min_speech_duration}s, "
            f"max_segment={config.max_segment_duration}s"
        )

        # Interim update configuration
        self.inactivity_timeout = config.inactivity_timeout
        self.interim_interval = config.interim_interval
        self.max_interim_duration = config.max_interim_duration
        logger.debug(
            f"Interim: timeout={config.inactivity_timeout}s, "
            f"interval={config.interim_interval}s, "
            f"max_duration={config.max_interim_duration}s"
        )

        # Buffer configuration
        self.max_buffer_samples = config.max_buffer_seconds * 16000
        logger.debug(f"Buffer: {config.max_buffer_seconds}s ({self.max_buffer_samples} samples)")

        # Diarization configuration (overlap threshold is global)
        Config.OVERLAP_THRESHOLD = config.overlap_threshold
        logger.debug(f"Overlap threshold: {config.overlap_threshold}")

        logger.info("Pipeline configuration applied")
        return self

    def _transcribe_interim(self, initial_prompt: str = "") -> List[AlignedSegment]:
        """Transcribe accumulated speech for interim update.

        Unlike _transcribe_speech_segment, this:
        - Transcribes only the last N seconds (max_interim_duration) for responsiveness
        - Does NOT update last_transcribed_sample (so final can re-transcribe)
        - Marks segments as is_final=False

        Args:
            initial_prompt: Conditioning prompt for ASR

        Returns:
            List of interim aligned segments
        """
        # Calculate speech buffer boundaries
        buffer_end = len(self.audio_buffer)

        # Cap interim to last max_interim_duration seconds from the END of buffer
        # This prevents jarring transitions where interim shows 3 words but final shows 15
        max_interim_samples = int(self.max_interim_duration * 16000)
        interim_start_in_buffer = max(0, buffer_end - max_interim_samples)

        if interim_start_in_buffer >= buffer_end:
            logger.debug("No speech audio in buffer for interim")
            return []

        # Extract only the last N seconds of speech audio
        audio_to_transcribe = self.audio_buffer[interim_start_in_buffer:buffer_end]
        segment_duration = len(audio_to_transcribe) / 16000

        if segment_duration < 0.5:  # Need at least 0.5s for meaningful interim
            logger.debug(f"Interim segment too short: {segment_duration:.2f}s")
            return []

        logger.info(f"Interim transcribing {segment_duration:.2f}s of speech (last {self.max_interim_duration}s)")

        # Calculate timestamp offset - based on where we're actually starting in the buffer
        interim_start_sample = self.buffer_start_sample + interim_start_in_buffer
        time_offset = interim_start_sample / 16000

        # Transcribe
        try:
            transcript_segments = self.asr.transcribe(
                audio_to_transcribe,
                initial_prompt=initial_prompt,
            )

            if not transcript_segments:
                logger.debug("ASR returned no segments for interim")
                return []

        except Exception as e:
            logger.error(f"Interim ASR failed: {e}")
            return []

        # Diarization (if enabled)
        if self.enable_diarization and self.diarizer is not None:
            try:
                speaker_segments = self.diarizer.process_chunk(
                    audio_to_transcribe,
                    sample_rate=16000,
                )
            except Exception as e:
                logger.error(f"Interim diarization failed: {e}")
                speaker_segments = []
        else:
            speaker_segments = []

        # Alignment
        try:
            aligned = align_transcript_with_speakers(
                transcript_segments,
                speaker_segments,
                overlap_threshold=self.config.OVERLAP_THRESHOLD,
            )
        except Exception as e:
            logger.error(f"Interim alignment failed: {e}")
            aligned = []

        # Adjust timestamps and mark as interim
        max_segment_end = segment_duration
        aligned = [
            AlignedSegment(
                start=time_offset + max(0, seg.start),
                end=time_offset + min(seg.end, max_segment_end),
                text=seg.text,
                speaker_id=seg.speaker_id,
                confidence=seg.confidence,
                is_final=False,  # Mark as interim
            )
            for seg in aligned
        ]

        # NOTE: Do NOT update last_transcribed_sample - final will re-transcribe
        logger.info(f"Interim produced {len(aligned)} segments")
        return aligned

    def _detect_repetition(self, text: str, threshold: float = 0.25) -> bool:
        """Detect hallucinated repetitions in transcription.

        Whisper sometimes hallucinates repeated phrases when audio is unclear.
        This method detects such patterns with aggressive filtering.

        Args:
            text: Transcribed text to check
            threshold: Ratio of repeated content to flag as hallucination (lowered to 0.25)

        Returns:
            True if text appears to be a hallucination, False otherwise
        """
        if not text or len(text) < 10:
            return False

        # Split into words
        words = text.lower().split()
        if len(words) < 3:
            return False

        # Check for repeated single words (e.g., "for for for")
        word_counts = Counter(words)
        most_common_word = word_counts.most_common(1)
        if most_common_word:
            word, count = most_common_word[0]
            # If a single word repeats 3+ times in a short segment, it's likely hallucination
            if count >= 3 and count / len(words) > 0.4:
                logger.info(f"Detected word repetition: '{word}' x{count}")
                return True

        # Check for consecutive repeated words (e.g., "so so so")
        consecutive_count = 1
        for i in range(1, len(words)):
            if words[i] == words[i - 1]:
                consecutive_count += 1
                if consecutive_count >= 3:
                    logger.info(f"Detected consecutive repetition: '{words[i]}' x{consecutive_count}")
                    return True
            else:
                consecutive_count = 1

        # Check for repeated phrases (2-5 word ngrams)
        for ngram_size in [2, 3, 4, 5]:
            if len(words) < ngram_size * 2:
                continue

            ngrams = [
                " ".join(words[i : i + ngram_size])
                for i in range(len(words) - ngram_size + 1)
            ]

            # Count occurrences
            counts = Counter(ngrams)
            most_common = counts.most_common(1)

            if most_common:
                phrase, count = most_common[0]
                # If any phrase repeats more than threshold ratio of total ngrams
                # Also flag if same phrase appears 3+ times regardless of ratio
                if count >= 3 or (count >= 2 and count / len(ngrams) > threshold):
                    logger.info(f"Detected phrase repetition: '{phrase}' x{count}")
                    return True

        return False
