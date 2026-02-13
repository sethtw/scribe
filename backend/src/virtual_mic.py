"""
Virtual Microphone for Pipeline Regression Testing.

This module provides a WebSocket client that injects pre-recorded audio files
into the transcription pipeline, simulating real-time microphone input.
This enables deterministic, repeatable testing of the entire pipeline.

Features:
- Load and normalize WAV files to 16kHz mono PCM
- Stream audio at configurable real-time factor (1.0 = real-time, 0.5 = 2x speed)
- Send audio chunks in the exact format expected by the backend
- Receive and log transcript responses
- Support for automated regression test scenarios

Usage:
    from src.virtual_mic import VirtualMic

    mic = VirtualMic(
        wav_path="test_audio.wav",
        websocket_url="ws://localhost:8000/ws",
    )

    # Optional: Register callback for received messages
    mic.on_message = lambda msg: print(f"Received: {msg}")

    # Run the virtual microphone session
    await mic.run()
"""

from __future__ import annotations

import asyncio
import base64
import json
import struct
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterator, Optional
import wave


@dataclass
class AudioFormat:
    """
    Audio format specification.

    Describes the sample rate, channels, and bit depth of audio data.
    """

    sample_rate: int = 16000  # Hz
    channels: int = 1  # 1 = mono, 2 = stereo
    sample_width: int = 2  # bytes per sample (2 = 16-bit)

    @property
    def bytes_per_second(self) -> int:
        """Calculate bytes per second for this format."""
        return self.sample_rate * self.channels * self.sample_width

    def chunk_duration_ms(self, chunk_size_bytes: int) -> float:
        """Calculate duration in milliseconds for a chunk of given size."""
        return (chunk_size_bytes / self.bytes_per_second) * 1000.0


def load_wav_file(wav_path: Path | str) -> tuple[bytes, AudioFormat]:
    """
    Load audio data from a WAV file.

    Args:
        wav_path: Path to the WAV file

    Returns:
        Tuple of (raw audio bytes, AudioFormat describing the format)

    Raises:
        FileNotFoundError: If the file doesn't exist
        wave.Error: If the file is not a valid WAV file
    """
    wav_path = Path(wav_path)
    if not wav_path.exists():
        raise FileNotFoundError(f"WAV file not found: {wav_path}")

    with wave.open(str(wav_path), "rb") as wav:
        audio_format = AudioFormat(
            sample_rate=wav.getframerate(),
            channels=wav.getnchannels(),
            sample_width=wav.getsampwidth(),
        )
        audio_data = wav.readframes(wav.getnframes())

    return audio_data, audio_format


def normalize_audio(
    audio_data: bytes,
    source_format: AudioFormat,
    target_format: AudioFormat,
) -> bytes:
    """
    Normalize audio to target format.

    Handles:
    - Stereo to mono conversion (averages channels)
    - Sample rate conversion (simple linear interpolation)

    Args:
        audio_data: Raw audio bytes in source format
        source_format: Format of the input audio
        target_format: Desired output format

    Returns:
        Normalized audio bytes in target format
    """
    # If formats match, return unchanged
    if (
        source_format.sample_rate == target_format.sample_rate
        and source_format.channels == target_format.channels
        and source_format.sample_width == target_format.sample_width
    ):
        return audio_data

    # Convert to samples for processing
    samples = _bytes_to_samples(audio_data, source_format)

    # Convert stereo to mono if needed
    if source_format.channels == 2 and target_format.channels == 1:
        samples = _stereo_to_mono(samples)

    # Resample if needed
    if source_format.sample_rate != target_format.sample_rate:
        samples = _resample(
            samples,
            source_format.sample_rate,
            target_format.sample_rate,
        )

    # Convert back to bytes
    return _samples_to_bytes(samples, target_format)


def _bytes_to_samples(audio_data: bytes, fmt: AudioFormat) -> list[int]:
    """Convert raw audio bytes to list of integer samples."""
    format_char = "h" if fmt.sample_width == 2 else "b"
    num_samples = len(audio_data) // fmt.sample_width
    return list(struct.unpack(f"<{num_samples}{format_char}", audio_data))


def _samples_to_bytes(samples: list[int], fmt: AudioFormat) -> bytes:
    """Convert list of samples to raw audio bytes."""
    format_char = "h" if fmt.sample_width == 2 else "b"
    return struct.pack(f"<{len(samples)}{format_char}", *samples)


def _stereo_to_mono(stereo_samples: list[int]) -> list[int]:
    """Convert interleaved stereo samples to mono by averaging channels."""
    mono_samples = []
    for i in range(0, len(stereo_samples), 2):
        left = stereo_samples[i]
        right = stereo_samples[i + 1] if i + 1 < len(stereo_samples) else left
        mono_samples.append((left + right) // 2)
    return mono_samples


def _resample(
    samples: list[int],
    source_rate: int,
    target_rate: int,
) -> list[int]:
    """
    Resample audio using linear interpolation.

    This is a simple implementation suitable for testing. For production
    use, consider using scipy.signal.resample or librosa.
    """
    ratio = target_rate / source_rate
    target_length = int(len(samples) * ratio)
    resampled = []

    for i in range(target_length):
        src_pos = i / ratio
        src_idx = int(src_pos)
        frac = src_pos - src_idx

        if src_idx + 1 < len(samples):
            # Linear interpolation
            sample = int(
                samples[src_idx] * (1 - frac) + samples[src_idx + 1] * frac
            )
        else:
            sample = samples[src_idx] if src_idx < len(samples) else 0

        resampled.append(sample)

    return resampled


def chunk_audio(audio_data: bytes, chunk_size: int) -> Iterator[bytes]:
    """
    Split audio data into chunks of specified size.

    Args:
        audio_data: Raw audio bytes
        chunk_size: Maximum size of each chunk in bytes

    Yields:
        Audio chunks (last chunk may be smaller than chunk_size)
    """
    for i in range(0, len(audio_data), chunk_size):
        yield audio_data[i : i + chunk_size]


def calculate_chunk_timing(chunk_size_bytes: int, audio_format: AudioFormat) -> float:
    """
    Calculate the delay in milliseconds for real-time streaming.

    Args:
        chunk_size_bytes: Size of each chunk in bytes
        audio_format: Audio format specification

    Returns:
        Delay in milliseconds to achieve real-time streaming
    """
    return audio_format.chunk_duration_ms(chunk_size_bytes)


class VirtualMic:
    """
    Virtual Microphone WebSocket client for pipeline testing.

    Simulates a real-time audio stream by reading a WAV file and
    sending it to the backend via WebSocket at the appropriate rate.
    """

    def __init__(
        self,
        wav_path: Path | str,
        websocket_url: str = "ws://localhost:8000/ws",
        chunk_size_bytes: int = 3200,  # 100ms at 16kHz mono 16-bit
        real_time_factor: float = 1.0,  # 1.0 = real-time, 0.5 = 2x speed
    ):
        """
        Initialize the virtual microphone.

        Args:
            wav_path: Path to the WAV file to stream
            websocket_url: WebSocket server URL
            chunk_size_bytes: Size of each audio chunk in bytes
            real_time_factor: Speed multiplier (1.0 = real-time)
        """
        self.wav_path = Path(wav_path)
        self.websocket_url = websocket_url
        self.chunk_size_bytes = chunk_size_bytes
        self.real_time_factor = real_time_factor

        # Load and normalize audio
        raw_audio, source_format = load_wav_file(self.wav_path)
        self.audio_format = AudioFormat(sample_rate=16000, channels=1, sample_width=2)
        self.audio_data = normalize_audio(raw_audio, source_format, self.audio_format)

        # Callbacks
        self.on_message: Optional[Callable[[dict[str, Any]], None]] = None

        # Internal state
        self._websocket: Any = None  # Will be set during run()
        self._streaming_complete = False
        self._pending_responses = 0
        self._received_messages: list[dict[str, Any]] = []

    @property
    def total_chunks(self) -> int:
        """Calculate total number of chunks."""
        return (len(self.audio_data) + self.chunk_size_bytes - 1) // self.chunk_size_bytes

    @property
    def duration_seconds(self) -> float:
        """Calculate total audio duration in seconds."""
        return len(self.audio_data) / self.audio_format.bytes_per_second

    async def run(self, timeout: float = 30.0) -> list[dict[str, Any]]:
        """
        Run the virtual microphone session.

        Connects to the WebSocket server, streams audio, and waits for responses.

        Args:
            timeout: Maximum time to wait for responses after streaming completes

        Returns:
            List of received messages from the server
        """
        import websockets

        async with websockets.connect(self.websocket_url) as ws:
            self._websocket = ws
            self._streaming_complete = False
            self._received_messages = []

            # Start receiving messages in background
            receive_task = asyncio.create_task(self._receive_messages())

            try:
                # Send start recording control
                await self._send_control("start_recording")

                # Stream audio
                await self._stream_audio()

                # Send stop recording control
                await self._send_control("stop_recording")

                self._streaming_complete = True

                # Wait for final responses
                await self._wait_for_responses(timeout)

            finally:
                receive_task.cancel()
                try:
                    await receive_task
                except asyncio.CancelledError:
                    pass

        return self._received_messages

    async def _stream_audio(self) -> None:
        """Stream all audio chunks to the server."""
        chunk_delay_ms = calculate_chunk_timing(
            self.chunk_size_bytes, self.audio_format
        )
        chunk_delay_sec = (chunk_delay_ms / 1000.0) * self.real_time_factor

        for seq, chunk in enumerate(chunk_audio(self.audio_data, self.chunk_size_bytes)):
            await self._send_chunk(seq, chunk)

            # Delay between chunks for real-time simulation
            if seq < self.total_chunks - 1:  # Don't delay after last chunk
                await asyncio.sleep(chunk_delay_sec)

    async def _send_chunk(self, sequence: int, chunk_data: bytes) -> None:
        """Send a single audio chunk to the server."""
        message = {
            "type": "audio_chunk",
            "sequence": sequence,
            "timestamp": time.time(),
            "audio_data": base64.b64encode(chunk_data).decode("ascii"),
        }
        await self._websocket.send(json.dumps(message))

    async def _send_control(self, action: str, params: Optional[dict] = None) -> None:
        """Send a control message to the server."""
        message = {
            "type": "control",
            "action": action,
            "params": params or {},
        }
        await self._websocket.send(json.dumps(message))

    async def _receive_messages(self) -> None:
        """Receive and process messages from the server."""
        try:
            while True:
                data = await self._websocket.recv()
                message = json.loads(data)
                self._received_messages.append(message)

                # Call user callback if registered
                if self.on_message:
                    self.on_message(message)

        except asyncio.CancelledError:
            raise
        except Exception as e:
            # Log but don't crash on receive errors
            print(f"Error receiving message: {e}")

    async def _wait_for_responses(self, timeout: float) -> None:
        """
        Wait for the server to finish processing.

        Uses a simple timeout-based approach. In a more sophisticated
        implementation, we could track pending chunk IDs and wait for
        specific acknowledgments.
        """
        # Simple approach: wait a fixed time after streaming completes
        # to allow the server to process the final chunks
        if self._streaming_complete and self._pending_responses == 0:
            return

        await asyncio.sleep(min(timeout, 2.0))


async def main():
    """Command-line entry point for the virtual microphone."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Virtual Microphone for Pipeline Testing"
    )
    parser.add_argument("wav_file", help="Path to WAV file to stream")
    parser.add_argument(
        "--url",
        default="ws://localhost:8000/ws",
        help="WebSocket server URL",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=3200,
        help="Chunk size in bytes (default: 3200 = 100ms)",
    )
    parser.add_argument(
        "--rtf",
        type=float,
        default=1.0,
        help="Real-time factor (1.0 = real-time, 0.5 = 2x speed)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Timeout for responses after streaming (seconds)",
    )

    args = parser.parse_args()

    def on_message(msg: dict):
        msg_type = msg.get("type", "unknown")
        if msg_type == "transcript_segment":
            text = msg.get("text", "")
            speaker = msg.get("speaker_id", "unknown")
            is_final = msg.get("is_final", False)
            status = "FINAL" if is_final else "interim"
            print(f"[{status}] [{speaker}] {text}")
        elif msg_type == "status_update":
            print(f"[STATUS] {msg.get('message', '')}")
        else:
            print(f"[{msg_type}] {msg}")

    mic = VirtualMic(
        wav_path=args.wav_file,
        websocket_url=args.url,
        chunk_size_bytes=args.chunk_size,
        real_time_factor=args.rtf,
    )
    mic.on_message = on_message

    print(f"Loading: {args.wav_file}")
    print(f"Duration: {mic.duration_seconds:.2f}s, Chunks: {mic.total_chunks}")
    print(f"Streaming to: {args.url}")
    print("-" * 40)

    messages = await mic.run(timeout=args.timeout)

    print("-" * 40)
    print(f"Session complete. Received {len(messages)} messages.")


if __name__ == "__main__":
    asyncio.run(main())
