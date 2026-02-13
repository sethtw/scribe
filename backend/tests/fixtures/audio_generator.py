"""
Audio fixture generator for pipeline regression testing.

Provides functions to programmatically generate test audio files:
- Pure silence (for VAD false-positive testing)
- White noise (for VAD rejection testing)
- Tone patterns (for basic signal detection)
- Speech-like audio patterns (approximates speech characteristics)

All generated audio is 16kHz mono 16-bit PCM format to match the pipeline input.
"""

import math
import random
import struct
import wave
from pathlib import Path
from typing import Iterator, List

# Standard audio format for all test fixtures
SAMPLE_RATE = 16000  # Hz
CHANNELS = 1  # Mono
SAMPLE_WIDTH = 2  # 16-bit = 2 bytes


def generate_silence(duration_seconds: float) -> bytes:
    """
    Generate pure silence audio.

    Args:
        duration_seconds: Duration of silence in seconds

    Returns:
        Raw PCM audio bytes (16kHz mono 16-bit)
    """
    num_samples = int(SAMPLE_RATE * duration_seconds)
    return struct.pack("<" + "h" * num_samples, *([0] * num_samples))


def generate_white_noise(
    duration_seconds: float,
    amplitude: float = 0.1,
    seed: int | None = None,
) -> bytes:
    """
    Generate white noise audio.

    Args:
        duration_seconds: Duration in seconds
        amplitude: Noise amplitude (0.0-1.0, relative to max)
        seed: Random seed for reproducibility (None for random)

    Returns:
        Raw PCM audio bytes (16kHz mono 16-bit)
    """
    if seed is not None:
        random.seed(seed)

    num_samples = int(SAMPLE_RATE * duration_seconds)
    max_value = 32767  # Max value for 16-bit signed
    scaled_amplitude = int(max_value * amplitude)

    samples = [random.randint(-scaled_amplitude, scaled_amplitude) for _ in range(num_samples)]
    return struct.pack("<" + "h" * num_samples, *samples)


def generate_tone(
    duration_seconds: float,
    frequency_hz: float = 440.0,
    amplitude: float = 0.5,
) -> bytes:
    """
    Generate a pure sine wave tone.

    Args:
        duration_seconds: Duration in seconds
        frequency_hz: Tone frequency in Hz
        amplitude: Amplitude (0.0-1.0)

    Returns:
        Raw PCM audio bytes (16kHz mono 16-bit)
    """
    num_samples = int(SAMPLE_RATE * duration_seconds)
    max_value = 32767

    samples = []
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        value = int(amplitude * max_value * math.sin(2 * math.pi * frequency_hz * t))
        samples.append(max(-32768, min(32767, value)))

    return struct.pack("<" + "h" * num_samples, *samples)


def generate_speech_like_audio(
    duration_seconds: float,
    speech_segments: list[tuple[float, float]] | None = None,
    speech_amplitude: float = 0.5,
    silence_amplitude: float = 0.01,
    seed: int | None = None,
) -> bytes:
    """
    Generate audio that approximates speech patterns.

    Creates alternating segments of "speech" (modulated noise/tones)
    and silence to simulate natural speaking patterns.

    Args:
        duration_seconds: Total duration in seconds
        speech_segments: List of (start, end) tuples for speech regions.
                        If None, generates random speech pattern.
        speech_amplitude: Amplitude during speech (0.0-1.0)
        silence_amplitude: Amplitude during silence (0.0-1.0)
        seed: Random seed for reproducibility

    Returns:
        Raw PCM audio bytes (16kHz mono 16-bit)
    """
    if seed is not None:
        random.seed(seed)

    num_samples = int(SAMPLE_RATE * duration_seconds)
    max_value = 32767

    # Default speech pattern if none provided
    if speech_segments is None:
        # Generate random speech bursts
        speech_segments = _generate_random_speech_pattern(duration_seconds, seed)

    # Create sample-level speech mask
    is_speech = [False] * num_samples
    for start, end in speech_segments:
        start_idx = int(start * SAMPLE_RATE)
        end_idx = int(end * SAMPLE_RATE)
        for i in range(max(0, start_idx), min(num_samples, end_idx)):
            is_speech[i] = True

    # Generate audio
    samples = []
    for i in range(num_samples):
        if is_speech[i]:
            # Speech: modulated noise + harmonic content
            # Fundamental frequency varies between 100-300 Hz (typical voice range)
            t = i / SAMPLE_RATE
            fundamental = 150 + 50 * math.sin(2 * math.pi * 2 * t)  # Slowly varying pitch

            # Combine harmonics for speech-like timbre
            harmonic_sum = 0
            for h in range(1, 5):  # First 4 harmonics
                harmonic_sum += (0.5 ** h) * math.sin(2 * math.pi * fundamental * h * t)

            # Add some noise for fricative-like quality
            noise = random.uniform(-0.3, 0.3)

            # Amplitude envelope (simple fade in/out at segment boundaries)
            envelope = min(1.0, (i % 1000) / 200, (1000 - (i % 1000)) / 200)

            value = int(speech_amplitude * max_value * envelope * (harmonic_sum + noise * 0.3))
        else:
            # Silence: very low noise floor
            value = random.randint(
                int(-silence_amplitude * max_value),
                int(silence_amplitude * max_value)
            )

        samples.append(max(-32768, min(32767, value)))

    return struct.pack("<" + "h" * num_samples, *samples)


def _generate_random_speech_pattern(
    duration_seconds: float,
    seed: int | None = None,
) -> list[tuple[float, float]]:
    """Generate random speech/silence pattern."""
    if seed is not None:
        random.seed(seed)

    segments = []
    current_time = 0.0

    while current_time < duration_seconds:
        # Random silence duration (0.3-1.5 seconds)
        silence_duration = random.uniform(0.3, 1.5)
        current_time += silence_duration

        if current_time >= duration_seconds:
            break

        # Random speech duration (0.5-3.0 seconds)
        speech_duration = random.uniform(0.5, 3.0)
        speech_end = min(current_time + speech_duration, duration_seconds)
        segments.append((current_time, speech_end))
        current_time = speech_end

    return segments


def generate_overlapping_speakers(
    duration_seconds: float,
    overlap_start: float,
    overlap_duration: float,
    speaker1_amplitude: float = 0.5,
    speaker2_amplitude: float = 0.4,
    seed: int | None = None,
) -> bytes:
    """
    Generate audio with two overlapping speakers.

    Creates a scenario where two speakers talk over each other,
    useful for testing diarization overlap handling.

    Args:
        duration_seconds: Total duration
        overlap_start: When the overlap begins (seconds)
        overlap_duration: How long the overlap lasts (seconds)
        speaker1_amplitude: First speaker amplitude
        speaker2_amplitude: Second speaker amplitude
        seed: Random seed

    Returns:
        Raw PCM audio bytes
    """
    if seed is not None:
        random.seed(seed)

    # Speaker 1: speaks from 0 to overlap_start + overlap_duration
    # Speaker 2: speaks from overlap_start to duration
    s1_segments = [(0.2, overlap_start + overlap_duration - 0.2)]
    s2_segments = [(overlap_start + 0.2, duration_seconds - 0.2)]

    # Generate each speaker's audio
    s1_audio = generate_speech_like_audio(
        duration_seconds,
        speech_segments=s1_segments,
        speech_amplitude=speaker1_amplitude,
        seed=seed,
    )

    s2_audio = generate_speech_like_audio(
        duration_seconds,
        speech_segments=s2_segments,
        speech_amplitude=speaker2_amplitude,
        seed=(seed + 1) if seed else None,
    )

    # Mix the two speakers
    num_samples = int(SAMPLE_RATE * duration_seconds)
    s1_samples = struct.unpack("<" + "h" * num_samples, s1_audio)
    s2_samples = struct.unpack("<" + "h" * num_samples, s2_audio)

    # Add samples (with clipping)
    mixed = []
    for s1, s2 in zip(s1_samples, s2_samples):
        mixed_value = s1 + s2
        mixed.append(max(-32768, min(32767, mixed_value)))

    return struct.pack("<" + "h" * num_samples, *mixed)


def save_wav(audio_data: bytes, path: Path | str) -> None:
    """
    Save raw PCM audio data to a WAV file.

    Args:
        audio_data: Raw PCM audio bytes (16kHz mono 16-bit)
        path: Output file path
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with wave.open(str(path), "w") as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(SAMPLE_WIDTH)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(audio_data)


def create_test_fixture_set(output_dir: Path | str) -> dict[str, Path]:
    """
    Create a complete set of regression test fixtures.

    Generates standard test audio files for pipeline validation:
    - silence_30s.wav: 30 seconds of silence
    - noise_low_10s.wav: Low-level white noise
    - noise_high_10s.wav: High-level white noise
    - tone_440hz_5s.wav: 440 Hz test tone
    - speech_pattern_10s.wav: Simulated speech pattern
    - overlap_speakers_10s.wav: Overlapping speaker scenario

    Args:
        output_dir: Directory to save fixtures

    Returns:
        Dictionary mapping fixture names to file paths
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    fixtures = {}

    # 1. Silence test (VAD should not trigger)
    silence = generate_silence(30.0)
    silence_path = output_dir / "silence_30s.wav"
    save_wav(silence, silence_path)
    fixtures["silence_30s"] = silence_path

    # 2. Low-level noise (VAD should not trigger)
    noise_low = generate_white_noise(10.0, amplitude=0.02, seed=42)
    noise_low_path = output_dir / "noise_low_10s.wav"
    save_wav(noise_low, noise_low_path)
    fixtures["noise_low_10s"] = noise_low_path

    # 3. High-level noise (may trigger VAD - tests threshold)
    noise_high = generate_white_noise(10.0, amplitude=0.3, seed=42)
    noise_high_path = output_dir / "noise_high_10s.wav"
    save_wav(noise_high, noise_high_path)
    fixtures["noise_high_10s"] = noise_high_path

    # 4. Test tone (for signal chain verification)
    tone = generate_tone(5.0, frequency_hz=440.0, amplitude=0.5)
    tone_path = output_dir / "tone_440hz_5s.wav"
    save_wav(tone, tone_path)
    fixtures["tone_440hz_5s"] = tone_path

    # 5. Speech-like pattern (should trigger VAD)
    speech = generate_speech_like_audio(10.0, seed=42)
    speech_path = output_dir / "speech_pattern_10s.wav"
    save_wav(speech, speech_path)
    fixtures["speech_pattern_10s"] = speech_path

    # 6. Overlapping speakers (diarization test)
    overlap = generate_overlapping_speakers(
        10.0,
        overlap_start=4.0,
        overlap_duration=2.0,
        seed=42,
    )
    overlap_path = output_dir / "overlap_speakers_10s.wav"
    save_wav(overlap, overlap_path)
    fixtures["overlap_speakers_10s"] = overlap_path

    return fixtures


if __name__ == "__main__":
    # Generate fixtures when run directly
    import sys

    output_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "audio"
    print(f"Generating test fixtures in: {output_dir}")

    fixtures = create_test_fixture_set(output_dir)

    for name, path in fixtures.items():
        print(f"  Created: {name} -> {path}")

    print("Done!")
