"""
Batch transcription API endpoints.

Provides REST API for uploading audio files and retrieving batch transcription results.
Uses InferencePipeline in batch_30s mode for optimal quality.
"""

import os
import uuid
import time
import tempfile
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, List
from dataclasses import replace

from fastapi import APIRouter, UploadFile, File, HTTPException, Form, BackgroundTasks
from fastapi.responses import JSONResponse
import numpy as np
import librosa

from src.batch_types import BatchConfig, BatchJob
from src.types import AlignedSegment, SpeakerSegment, TranscriptSegment
from src.asr import WhisperASR
from src.vad import SileroVAD
from src.diarization import StreamingDiarizer
from src.alignment import align_transcript_with_speakers


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/batch", tags=["batch"])

# Maximum upload file size (500 MB)
MAX_UPLOAD_BYTES = 500 * 1024 * 1024

# Temp directory for uploaded files (cross-platform)
BATCH_TEMP_DIR = Path(tempfile.gettempdir()) / "scribe_batch"
BATCH_TEMP_DIR.mkdir(parents=True, exist_ok=True)

# In-memory job storage (replace with database for production)
jobs: Dict[str, BatchJob] = {}

# Cancellation flags (mutable, separate from frozen BatchJob)
cancellation_flags: Dict[str, bool] = {}

# Cached model instances (reuse across jobs to avoid reloading)
_cached_asr: Dict[str, WhisperASR] = {}  # key: f"{model_size}_{device}_{compute_type}"
_cached_vad: Optional[SileroVAD] = None
_cached_diarizer: Optional[StreamingDiarizer] = None


def load_audio_file(file_path: str) -> tuple[np.ndarray, int]:
    """Load audio file and convert to PCM format.

    Args:
        file_path: Path to audio file

    Returns:
        Tuple of (audio_data, sample_rate)

    Raises:
        ValueError: If file cannot be loaded
    """
    try:
        # Load with librosa (handles most formats)
        audio, sr = librosa.load(file_path, sr=16000, mono=True)

        # Convert to int16 PCM
        audio_int16 = (audio * 32767).astype(np.int16)

        return audio_int16, sr
    except Exception as e:
        raise ValueError(f"Failed to load audio file: {str(e)}")


def process_batch_audio(
    audio_data: np.ndarray,
    sample_rate: int,
    model_size: str,
    device: str,
    compute_type: str,
    enable_vad: bool,
    enable_diarization: bool,
    initial_prompt: str,
    job_id: str,
) -> List[AlignedSegment]:
    """Process audio file in batch mode (optimized for quality, not streaming).

    Uses 30-second chunks (optimal for Whisper) without streaming overhead.

    Args:
        audio_data: Audio samples (int16 PCM)
        sample_rate: Sample rate (should be 16000)
        model_size: Whisper model size
        device: "cuda" or "cpu"
        compute_type: Compute type for Whisper
        enable_vad: Whether to use VAD to skip silence
        enable_diarization: Whether to identify speakers
        initial_prompt: Conditioning prompt for Whisper

    Returns:
        List of AlignedSegment with transcripts and speaker labels
    """
    global _cached_asr, _cached_vad, _cached_diarizer

    logger.info(f"Batch processing: {len(audio_data)/sample_rate:.1f}s audio")

    # Get or create cached ASR instance (avoid reloading model)
    asr_cache_key = f"{model_size}_{device}_{compute_type}"
    if asr_cache_key not in _cached_asr:
        logger.info(f"Creating new ASR instance: {asr_cache_key}")
        _cached_asr[asr_cache_key] = WhisperASR(
            model_size=model_size,
            device=device,
            compute_type=compute_type,
        )
    else:
        logger.info(f"Reusing cached ASR instance: {asr_cache_key}")
    asr = _cached_asr[asr_cache_key]

    # Get or create cached VAD instance
    if enable_vad:
        if _cached_vad is None:
            logger.info("Creating new VAD instance")
            _cached_vad = SileroVAD(threshold=0.5)
        vad = _cached_vad
    else:
        vad = None

    # Get or create cached diarizer instance
    if enable_diarization:
        if _cached_diarizer is None:
            logger.info("Creating new Diarizer instance")
            _cached_diarizer = StreamingDiarizer(device=device)
        # Reset diarizer state for new job
        _cached_diarizer.reset_session()
        diarizer = _cached_diarizer
    else:
        diarizer = None

    # Convert int16 to float32 for processing
    audio_float = audio_data.astype(np.float32) / 32768.0

    # Process in optimal 30-second chunks (Whisper's training length)
    chunk_duration = 30.0  # seconds
    chunk_samples = int(chunk_duration * sample_rate)

    all_segments: List[AlignedSegment] = []
    cumulative_time = 0.0

    # Calculate total chunks for progress logging
    total_chunks = (len(audio_float) + chunk_samples - 1) // chunk_samples
    chunk_num = 0

    for chunk_start in range(0, len(audio_float), chunk_samples):
        chunk_num += 1
        # Check for cancellation
        if cancellation_flags.get(job_id, False):
            logger.info(f"Job {job_id} cancelled by user")
            raise RuntimeError("Job cancelled by user")

        chunk_end = min(chunk_start + chunk_samples, len(audio_float))
        chunk = audio_float[chunk_start:chunk_end]

        # Skip silence if VAD enabled
        if vad:
            if vad.is_silence(chunk):
                logger.info(f"Job {job_id}: Skipping silent chunk {chunk_num}/{total_chunks}")
                cumulative_time += len(chunk) / sample_rate
                continue

        # Transcribe chunk
        logger.info(f"Job {job_id}: Transcribing chunk {chunk_num}/{total_chunks} ({len(chunk)/sample_rate:.1f}s at {cumulative_time:.1f}s)")

        transcript_segments_raw = asr.transcribe(
            audio=chunk,
            initial_prompt=initial_prompt,
        )

        # Adjust timestamps to absolute position (use replace() to preserve all fields)
        transcript_segments = []
        for seg in transcript_segments_raw:
            # Adjust word timestamps too (use dataclasses.replace for frozen dataclass)
            adjusted_words = tuple(
                replace(word, start=word.start + cumulative_time, end=word.end + cumulative_time)
                for word in seg.words
            ) if seg.words else ()

            # Create new segment with adjusted timestamps (preserves all fields including confidence)
            adjusted_seg = replace(
                seg,
                start=seg.start + cumulative_time,
                end=seg.end + cumulative_time,
                words=adjusted_words,
            )
            transcript_segments.append(adjusted_seg)

        # Speaker diarization if enabled
        if diarizer and transcript_segments:
            # Use process_audio for batch (windowed embedding, better quality)
            raw_speaker_segments = diarizer.process_audio(chunk, sample_rate)
            # Adjust timestamps to absolute position
            speaker_segments = [
                SpeakerSegment(
                    start=s.start + cumulative_time,
                    end=s.end + cumulative_time,
                    speaker_id=s.speaker_id,
                )
                for s in raw_speaker_segments
            ]

            # Align transcripts with speakers
            aligned = align_transcript_with_speakers(
                transcript_segments=transcript_segments,
                speaker_segments=speaker_segments,
            )
            all_segments.extend(aligned)
        else:
            # No diarization - use generic speaker
            for seg in transcript_segments:
                all_segments.append(AlignedSegment(
                    start=seg.start,
                    end=seg.end,
                    text=seg.text,
                    speaker_id="Speaker 1",
                    confidence=seg.confidence,
                    is_final=True,
                    avg_logprob=seg.avg_logprob,
                    no_speech_prob=seg.no_speech_prob,
                    compression_ratio=seg.compression_ratio,
                ))

        cumulative_time += len(chunk) / sample_rate

    logger.info(f"Batch processing complete: {len(all_segments)} segments")
    return all_segments


def _update_job(job_id: str, **kwargs) -> Optional[BatchJob]:
    """Safely update a job's status, guarding against deleted jobs.

    Returns the updated job, or None if the job was deleted (cancelled).
    """
    current = jobs.get(job_id)
    if current is None:
        logger.warning(f"Job {job_id} no longer exists (cancelled?), skipping update")
        return None
    updated = current.with_status(**kwargs)
    jobs[job_id] = updated
    return updated


def process_batch_job(job_id: str) -> None:
    """Process a batch transcription job.

    Updates job status in-place as processing progresses.
    Guards against race conditions if the job is deleted mid-processing.

    Args:
        job_id: Job identifier to process
    """
    job = jobs.get(job_id)
    if not job:
        logger.error(f"Job {job_id} not found")
        return

    temp_file_path: Optional[Path] = None

    try:
        logger.info(f"Starting batch job {job_id}: {job.filename}")

        # Load audio file
        _update_job(job_id, status="loading_audio", started_at=datetime.now())

        temp_file_path = BATCH_TEMP_DIR / f"batch_{job_id}{Path(job.filename).suffix}"
        if not temp_file_path.exists():
            raise FileNotFoundError(f"Temp file not found: {temp_file_path}")

        audio_data, sample_rate = load_audio_file(str(temp_file_path))
        audio_duration = len(audio_data) / sample_rate

        logger.info(f"Job {job_id}: Audio loaded ({audio_duration:.2f}s)")

        # Update status to loading model
        _update_job(job_id, status="loading_model")
        logger.info(f"Job {job_id}: Loading model {job.config.model_size}...")

        # Process audio using batch-optimized approach
        _update_job(job_id, status="transcribing")
        start_time = time.time()
        results = process_batch_audio(
            audio_data=audio_data,
            sample_rate=sample_rate,
            model_size=job.config.model_size,
            device=job.config.device,
            compute_type=job.config.compute_type,
            enable_vad=job.config.enable_vad,
            enable_diarization=job.config.enable_diarization,
            initial_prompt=job.config.initial_prompt,
            job_id=job_id,
        )

        processing_time = time.time() - start_time
        rtf = processing_time / audio_duration if audio_duration > 0 else 0

        logger.info(
            f"Job {job_id} completed: {len(results)} segments, "
            f"RTF={rtf:.3f}, duration={audio_duration:.2f}s"
        )

        # Update job with results (guard against deleted job)
        _update_job(
            job_id,
            status="completed",
            completed_at=datetime.now(),
            result=results,
            audio_duration_seconds=audio_duration,
            processing_time_seconds=processing_time,
            rtf=rtf,
        )

    except Exception as e:
        logger.error(f"Job {job_id} failed: {str(e)}", exc_info=True)
        _update_job(
            job_id,
            status="failed",
            completed_at=datetime.now(),
            error_message=str(e),
        )

    finally:
        # Clean up cancellation flag
        cancellation_flags.pop(job_id, None)

        # Clean up temp file
        if temp_file_path and temp_file_path.exists():
            try:
                temp_file_path.unlink()
                logger.debug(f"Cleaned up temp file: {temp_file_path}")
            except Exception as e:
                logger.warning(f"Failed to clean up temp file: {e}")


@router.post("/transcribe")
async def upload_and_transcribe(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    model_size: str = Form("large-v2"),
    enable_vad: bool = Form(True),
    enable_diarization: bool = Form(True),
    initial_prompt: str = Form(""),
    language: str = Form("en"),
) -> JSONResponse:
    """Upload audio file and start batch transcription.

    Args:
        file: Audio file (WAV, MP3, FLAC, etc.)
        model_size: Whisper model size (tiny, base, small, medium, large-v2)
        enable_vad: Enable voice activity detection
        enable_diarization: Enable speaker diarization
        initial_prompt: Initial prompt for Whisper
        language: Language code (en, es, fr, etc.)

    Returns:
        JSON response with job_id and initial status

    Raises:
        HTTPException: If file is invalid or processing fails
    """
    # Validate file extension
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    ext = Path(file.filename).suffix.lower()
    valid_extensions = {".wav", ".mp3", ".flac", ".m4a", ".ogg", ".opus"}
    if ext not in valid_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file format. Supported: {', '.join(valid_extensions)}"
        )

    # Enforce file size limit
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {MAX_UPLOAD_BYTES // (1024 * 1024)} MB"
        )

    # Create batch config
    try:
        config = BatchConfig(
            model_size=model_size,
            enable_vad=enable_vad,
            enable_diarization=enable_diarization,
            initial_prompt=initial_prompt,
            language=language,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Save uploaded file temporarily (cross-platform temp dir)
    temp_file_path = BATCH_TEMP_DIR / f"batch_{job_id}{ext}"
    try:
        with open(temp_file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save uploaded file: {str(e)}"
        )

    # Create job
    job = BatchJob(
        job_id=job_id,
        filename=file.filename,
        status="queued",
        config=config,
        created_at=datetime.now(),
    )

    jobs[job_id] = job

    # Start processing in background (non-blocking)
    background_tasks.add_task(process_batch_job, job_id)

    # Return job immediately with queued status
    return JSONResponse(content=job.to_dict(), status_code=202)


@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str) -> JSONResponse:
    """Get status and results of a batch transcription job.

    Args:
        job_id: Job identifier

    Returns:
        JSON response with job status and results (if completed)

    Raises:
        HTTPException: If job not found
    """
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return JSONResponse(content=job.to_dict())


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str) -> JSONResponse:
    """Delete a batch transcription job and cancel if still processing.

    Args:
        job_id: Job identifier

    Returns:
        Success message

    Raises:
        HTTPException: If job not found
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    # Set cancellation flag to stop processing if still running
    cancellation_flags[job_id] = True
    logger.info(f"Cancellation requested for job {job_id}")

    # Delete job from storage
    del jobs[job_id]

    # Clean up cancellation flag after a delay (job should stop soon)
    # In production, use a background task to clean this up
    return JSONResponse(content={"message": "Job cancelled and deleted successfully"})
