/**
 * Audio configuration constants
 */

import type { AudioStreamConfig, GainSettings } from '../types/audio';

export const AUDIO_CONFIG: AudioStreamConfig = {
  sampleRate: 16000, // 16kHz mono for Whisper compatibility
  channels: 1,       // Mono
  echoCancellation: false, // Disable for music capture
  noiseSuppression: false, // Disable to preserve all audio
  autoGainControl: false,  // Manual gain control via UI
};

export const GAIN_DEFAULTS: GainSettings = {
  microphone: 0,   // 0dB (unity gain)
  system: -15,     // -15dB attenuation (system audio typically louder)
};

export const CHUNK_SIZE_MS = 500; // 500ms chunks balance latency/overhead

export const AUDIO_CONSTRAINTS = {
  microphone: {
    audio: {
      sampleRate: AUDIO_CONFIG.sampleRate,
      channelCount: AUDIO_CONFIG.channels,
      echoCancellation: AUDIO_CONFIG.echoCancellation,
      noiseSuppression: AUDIO_CONFIG.noiseSuppression,
      autoGainControl: AUDIO_CONFIG.autoGainControl,
    },
  },
  systemAudio: {
    audio: {
      echoCancellation: false,
      noiseSuppression: false,
      autoGainControl: false,
    },
    video: false, // Required for getDisplayMedia, but we ignore video
    preferCurrentTab: false,
    systemAudio: 'include' as const,
  },
};
