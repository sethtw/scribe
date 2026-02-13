"""
Test fixtures package for pipeline regression testing.

This package provides:
- Audio fixture generators for various test scenarios
- Pre-generated test audio files (silence, noise, speech samples)
- Helper functions for creating custom test audio
"""

from .audio_generator import (
    generate_silence,
    generate_white_noise,
    generate_tone,
    generate_speech_like_audio,
    save_wav,
    SAMPLE_RATE,
    CHANNELS,
    SAMPLE_WIDTH,
)

__all__ = [
    "generate_silence",
    "generate_white_noise",
    "generate_tone",
    "generate_speech_like_audio",
    "save_wav",
    "SAMPLE_RATE",
    "CHANNELS",
    "SAMPLE_WIDTH",
]
