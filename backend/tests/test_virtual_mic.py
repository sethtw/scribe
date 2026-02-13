"""
Tests for the Virtual Microphone script.

The Virtual Microphone allows injecting pre-recorded audio files into the
pipeline for deterministic regression testing. It simulates real-time
audio streaming by chunking WAV files and sending them via WebSocket
at the correct sample rate.
"""

import asyncio
import base64
import io
import json
import struct
import tempfile
import wave
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.virtual_mic import (
    VirtualMic,
    load_wav_file,
    normalize_audio,
    chunk_audio,
    calculate_chunk_timing,
    AudioFormat,
)


class TestAudioFormat:
    """Tests for the AudioFormat configuration class."""

    def test_default_format(self):
        """Default format should be 16kHz mono 16-bit PCM."""
        fmt = AudioFormat()
        assert fmt.sample_rate == 16000
        assert fmt.channels == 1
        assert fmt.sample_width == 2  # 16-bit = 2 bytes

    def test_custom_format(self):
        """Should allow custom audio format configuration."""
        fmt = AudioFormat(sample_rate=44100, channels=2, sample_width=4)
        assert fmt.sample_rate == 44100
        assert fmt.channels == 2
        assert fmt.sample_width == 4

    def test_bytes_per_second(self):
        """Should calculate bytes per second correctly."""
        fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)
        # 16000 samples * 1 channel * 2 bytes = 32000 bytes/sec
        assert fmt.bytes_per_second == 32000

    def test_chunk_duration_ms(self):
        """Should calculate chunk duration from byte size."""
        fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)
        # 1000 bytes / 32000 bytes/sec = 0.03125 sec = 31.25 ms
        assert fmt.chunk_duration_ms(1000) == pytest.approx(31.25)


class TestLoadWavFile:
    """Tests for loading and parsing WAV files."""

    @pytest.fixture
    def sample_wav(self, tmp_path):
        """Create a sample WAV file for testing."""
        wav_path = tmp_path / "test.wav"
        with wave.open(str(wav_path), "w") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(16000)
            # Generate 1 second of silence (16000 samples)
            samples = struct.pack("<" + "h" * 16000, *([0] * 16000))
            wav.writeframes(samples)
        return wav_path

    @pytest.fixture
    def stereo_wav(self, tmp_path):
        """Create a stereo WAV file for testing."""
        wav_path = tmp_path / "stereo.wav"
        with wave.open(str(wav_path), "w") as wav:
            wav.setnchannels(2)
            wav.setsampwidth(2)
            wav.setframerate(44100)
            # Generate 0.5 seconds of stereo silence
            samples = struct.pack("<" + "h" * 44100, *([0] * 44100))
            wav.writeframes(samples)
        return wav_path

    def test_load_wav_returns_bytes(self, sample_wav):
        """Should return raw audio bytes from WAV file."""
        audio_data, info = load_wav_file(sample_wav)
        assert isinstance(audio_data, bytes)
        assert len(audio_data) > 0

    def test_load_wav_returns_info(self, sample_wav):
        """Should return audio format information."""
        audio_data, info = load_wav_file(sample_wav)
        assert info.sample_rate == 16000
        assert info.channels == 1
        assert info.sample_width == 2

    def test_load_wav_file_not_found(self, tmp_path):
        """Should raise FileNotFoundError for missing file."""
        with pytest.raises(FileNotFoundError):
            load_wav_file(tmp_path / "nonexistent.wav")

    def test_load_stereo_wav(self, stereo_wav):
        """Should load stereo WAV files."""
        audio_data, info = load_wav_file(stereo_wav)
        assert info.channels == 2
        assert info.sample_rate == 44100


class TestNormalizeAudio:
    """Tests for audio normalization (resampling and format conversion)."""

    def test_passthrough_when_format_matches(self):
        """Should return unchanged audio when format already matches."""
        audio_data = b"\x00" * 1000
        source_fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)
        target_fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)

        result = normalize_audio(audio_data, source_fmt, target_fmt)
        assert result == audio_data

    def test_stereo_to_mono_conversion(self):
        """Should convert stereo to mono by averaging channels."""
        # Create stereo samples: L=100, R=200 -> mono should be ~150
        source_fmt = AudioFormat(sample_rate=16000, channels=2, sample_width=2)
        target_fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)

        # Pack stereo samples (4 bytes per frame)
        stereo_samples = struct.pack("<hh", 100, 200)
        result = normalize_audio(stereo_samples, source_fmt, target_fmt)

        # Unpack mono result
        mono_value = struct.unpack("<h", result)[0]
        assert mono_value == 150  # Average of 100 and 200

    def test_resample_to_target_rate(self):
        """Should resample to target sample rate."""
        # Create 1 second at 44100 Hz
        source_fmt = AudioFormat(sample_rate=44100, channels=1, sample_width=2)
        target_fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)

        # Generate sine wave samples (just zeros for simplicity)
        audio_data = struct.pack("<" + "h" * 44100, *([0] * 44100))
        result = normalize_audio(audio_data, source_fmt, target_fmt)

        # Result should be approximately 16000 samples
        expected_samples = 16000
        actual_samples = len(result) // 2  # 2 bytes per sample
        assert abs(actual_samples - expected_samples) < 100  # Allow small variance


class TestChunkAudio:
    """Tests for splitting audio into transmission chunks."""

    def test_chunks_correct_size(self):
        """Should split audio into chunks of specified size."""
        audio_data = b"\x00" * 10000
        chunk_size = 2048

        chunks = list(chunk_audio(audio_data, chunk_size))

        # All chunks except last should be exactly chunk_size
        for chunk in chunks[:-1]:
            assert len(chunk) == chunk_size

    def test_last_chunk_may_be_smaller(self):
        """Last chunk may be smaller than chunk_size."""
        audio_data = b"\x00" * 5000
        chunk_size = 2048

        chunks = list(chunk_audio(audio_data, chunk_size))

        # 5000 / 2048 = 2 full chunks + remainder
        assert len(chunks) == 3
        assert len(chunks[0]) == 2048
        assert len(chunks[1]) == 2048
        assert len(chunks[2]) == 5000 - 2048 * 2

    def test_chunk_generator_yields_in_order(self):
        """Should yield chunks in sequential order."""
        audio_data = bytes(range(256)) * 10  # 2560 bytes with pattern
        chunk_size = 256

        chunks = list(chunk_audio(audio_data, chunk_size))

        # Verify order by checking first byte of each chunk
        for i, chunk in enumerate(chunks):
            assert chunk[0] == 0  # Pattern repeats from 0


class TestCalculateChunkTiming:
    """Tests for calculating chunk transmission timing."""

    def test_timing_based_on_sample_rate(self):
        """Should calculate delay based on chunk size and sample rate."""
        fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)
        chunk_size = 3200  # 3200 bytes = 100ms at 16kHz mono 16-bit

        delay_ms = calculate_chunk_timing(chunk_size, fmt)
        assert delay_ms == pytest.approx(100.0)

    def test_small_chunk_timing(self):
        """Should calculate correct timing for small chunks."""
        fmt = AudioFormat(sample_rate=16000, channels=1, sample_width=2)
        chunk_size = 320  # 320 bytes = 10ms

        delay_ms = calculate_chunk_timing(chunk_size, fmt)
        assert delay_ms == pytest.approx(10.0)


class TestVirtualMic:
    """Tests for the VirtualMic WebSocket client."""

    @pytest.fixture
    def sample_wav(self, tmp_path):
        """Create a sample WAV file for testing."""
        wav_path = tmp_path / "test.wav"
        with wave.open(str(wav_path), "w") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(16000)
            # Generate 0.5 seconds of silence
            samples = struct.pack("<" + "h" * 8000, *([0] * 8000))
            wav.writeframes(samples)
        return wav_path

    @pytest.fixture
    def virtual_mic(self, sample_wav):
        """Create a VirtualMic instance for testing."""
        return VirtualMic(
            wav_path=sample_wav,
            websocket_url="ws://localhost:8000/ws",
            chunk_size_bytes=3200,
        )

    def test_init_loads_audio(self, virtual_mic):
        """Should load audio file on initialization."""
        assert virtual_mic.audio_data is not None
        assert len(virtual_mic.audio_data) > 0

    def test_init_normalizes_audio(self, virtual_mic):
        """Should normalize audio to 16kHz mono."""
        # Audio should be normalized to target format
        assert virtual_mic.audio_format.sample_rate == 16000
        assert virtual_mic.audio_format.channels == 1

    def test_chunk_count(self, virtual_mic):
        """Should calculate correct number of chunks."""
        # 0.5 seconds at 16kHz mono 16-bit = 16000 bytes
        # 16000 / 3200 = 5 chunks
        assert virtual_mic.total_chunks == 5

    def test_duration_seconds(self, virtual_mic):
        """Should calculate total audio duration."""
        assert virtual_mic.duration_seconds == pytest.approx(0.5, rel=0.1)

    @pytest.mark.asyncio
    async def test_send_audio_chunk_format(self, virtual_mic):
        """Should send audio chunks in correct WebSocket format."""
        mock_ws = AsyncMock()
        virtual_mic._websocket = mock_ws

        # Send first chunk
        await virtual_mic._send_chunk(0, b"\x00" * 3200)

        # Verify message format
        mock_ws.send.assert_called_once()
        message = json.loads(mock_ws.send.call_args[0][0])

        assert message["type"] == "audio_chunk"
        assert message["sequence"] == 0
        assert "timestamp" in message
        assert "audio_data" in message

        # Verify base64 encoding
        decoded = base64.b64decode(message["audio_data"])
        assert len(decoded) == 3200

    @pytest.mark.asyncio
    async def test_stream_all_chunks(self, virtual_mic):
        """Should stream all audio chunks sequentially."""
        mock_ws = AsyncMock()
        chunks_sent = []

        async def capture_send(data):
            chunks_sent.append(json.loads(data))

        mock_ws.send = capture_send

        with patch.object(virtual_mic, "_websocket", mock_ws):
            with patch("asyncio.sleep", new_callable=AsyncMock):
                await virtual_mic._stream_audio()

        # Should have sent all chunks
        assert len(chunks_sent) == virtual_mic.total_chunks

        # Sequence numbers should be incrementing
        for i, chunk in enumerate(chunks_sent):
            assert chunk["sequence"] == i

    @pytest.mark.asyncio
    async def test_real_time_factor(self, virtual_mic):
        """Should respect real-time factor for streaming speed."""
        mock_ws = AsyncMock()
        sleep_times = []

        async def capture_sleep(delay):
            sleep_times.append(delay)

        with patch.object(virtual_mic, "_websocket", mock_ws):
            with patch("asyncio.sleep", side_effect=capture_sleep):
                await virtual_mic._stream_audio()

        # Should have appropriate delays between chunks
        assert len(sleep_times) > 0

    @pytest.mark.asyncio
    async def test_accelerated_playback(self, sample_wav):
        """Should support accelerated playback with rtf < 1."""
        virtual_mic = VirtualMic(
            wav_path=sample_wav,
            websocket_url="ws://localhost:8000/ws",
            chunk_size_bytes=3200,
            real_time_factor=0.5,  # 2x speed
        )

        mock_ws = AsyncMock()
        sleep_times = []

        async def capture_sleep(delay):
            sleep_times.append(delay)

        with patch.object(virtual_mic, "_websocket", mock_ws):
            with patch("asyncio.sleep", side_effect=capture_sleep):
                await virtual_mic._stream_audio()

        # Delays should be halved with rtf=0.5
        expected_delay = 0.1 * 0.5  # 100ms chunk * 0.5 rtf = 50ms
        for delay in sleep_times:
            assert delay == pytest.approx(expected_delay, rel=0.2)

    @pytest.mark.asyncio
    async def test_receive_messages_callback(self, virtual_mic):
        """Should call callback when receiving server messages."""
        mock_ws = AsyncMock()
        received_messages = []

        def on_message(msg):
            received_messages.append(msg)

        virtual_mic.on_message = on_message

        # Simulate receiving a transcript segment
        mock_ws.recv = AsyncMock(
            side_effect=[
                json.dumps(
                    {
                        "type": "transcript_segment",
                        "text": "Hello world",
                        "speaker_id": "speaker_0",
                        "start_time": 0.0,
                        "end_time": 1.0,
                        "confidence": 0.95,
                        "is_final": True,
                    }
                ),
                asyncio.CancelledError(),  # End receive loop
            ]
        )

        with patch.object(virtual_mic, "_websocket", mock_ws):
            try:
                await virtual_mic._receive_messages()
            except asyncio.CancelledError:
                pass

        assert len(received_messages) == 1
        assert received_messages[0]["type"] == "transcript_segment"
        assert received_messages[0]["text"] == "Hello world"

    @pytest.mark.asyncio
    async def test_wait_for_completion(self, virtual_mic):
        """Should wait for all expected responses before closing."""
        mock_ws = AsyncMock()
        virtual_mic._websocket = mock_ws
        virtual_mic._streaming_complete = True
        virtual_mic._pending_responses = 0

        # Should complete immediately when no pending responses
        await asyncio.wait_for(
            virtual_mic._wait_for_responses(timeout=1.0), timeout=2.0
        )

    @pytest.mark.asyncio
    async def test_send_control_start(self, virtual_mic):
        """Should send start_recording control message."""
        mock_ws = AsyncMock()
        virtual_mic._websocket = mock_ws

        await virtual_mic._send_control("start_recording")

        mock_ws.send.assert_called_once()
        message = json.loads(mock_ws.send.call_args[0][0])
        assert message["type"] == "control"
        assert message["action"] == "start_recording"

    @pytest.mark.asyncio
    async def test_send_control_stop(self, virtual_mic):
        """Should send stop_recording control message."""
        mock_ws = AsyncMock()
        virtual_mic._websocket = mock_ws

        await virtual_mic._send_control("stop_recording")

        mock_ws.send.assert_called_once()
        message = json.loads(mock_ws.send.call_args[0][0])
        assert message["type"] == "control"
        assert message["action"] == "stop_recording"


class TestVirtualMicIntegration:
    """Integration tests for VirtualMic with real WebSocket server."""

    @pytest.fixture
    def silence_wav(self, tmp_path):
        """Create a 1-second silence WAV file."""
        wav_path = tmp_path / "silence.wav"
        with wave.open(str(wav_path), "w") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(16000)
            samples = struct.pack("<" + "h" * 16000, *([0] * 16000))
            wav.writeframes(samples)
        return wav_path

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires running backend server")
    async def test_connect_to_server(self, silence_wav):
        """Should connect to WebSocket server successfully."""
        mic = VirtualMic(
            wav_path=silence_wav,
            websocket_url="ws://localhost:8000/ws",
        )

        # This would require a running server
        await mic.run()

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires running backend server")
    async def test_silence_test_scenario(self, silence_wav):
        """Silence test: should produce zero VAD triggers and zero hallucinations."""
        received_transcripts = []

        def on_message(msg):
            if msg.get("type") == "transcript_segment":
                received_transcripts.append(msg)

        mic = VirtualMic(
            wav_path=silence_wav,
            websocket_url="ws://localhost:8000/ws",
        )
        mic.on_message = on_message

        await mic.run()

        # Pure silence should not trigger any transcription
        assert len(received_transcripts) == 0
