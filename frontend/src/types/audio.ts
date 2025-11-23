/**
 * Type definitions for audio capture and processing
 */

export type AudioSourceType = 'microphone' | 'system';

export interface AudioStreamConfig {
  sampleRate: number;
  channels: number;
  echoCancellation: boolean;
  noiseSuppression: boolean;
  autoGainControl: boolean;
}

export interface AudioChunk {
  data: Float32Array;
  timestamp: number;
  duration: number;
}

export interface RecordingState {
  isRecording: boolean;
  isPaused: boolean;
  startTime: number | null;
  duration: number;
}

export interface AudioLevels {
  mic: number;
  system: number;
}

export interface GainSettings {
  microphone: number; // dB (-20 to +20)
  system: number;     // dB (-30 to 0)
}

export interface PermissionStatus {
  microphone: boolean;
  systemAudio: boolean;
}
