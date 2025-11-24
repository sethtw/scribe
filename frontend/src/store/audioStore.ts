/**
 * Audio capture state management using Zustand
 */

import { create } from 'zustand';
import type {
  RecordingState,
  AudioLevels,
  GainSettings,
  PermissionStatus,
} from '../types/audio';
import { GAIN_DEFAULTS } from '../config/audio';
import { DualSourceAudioCapture } from '../lib/audioCapture';

interface AudioStore {
  // State
  recordingState: RecordingState;
  audioLevels: AudioLevels;
  gainSettings: GainSettings;
  permissions: PermissionStatus;
  error: string | null;
  captureReady: boolean;
  captureInstance: DualSourceAudioCapture | null;

  // Actions
  setRecordingState: (state: RecordingState) => void;
  setAudioLevels: (levels: AudioLevels) => void;
  setGainSettings: (settings: GainSettings) => void;
  setPermissions: (permissions: PermissionStatus) => void;
  setError: (error: string | null) => void;
  setCaptureReady: (ready: boolean) => void;
  setCaptureInstance: (instance: DualSourceAudioCapture | null) => void;
  resetState: () => void;
}

const initialState = {
  recordingState: {
    isRecording: false,
    isPaused: false,
    startTime: null,
    duration: 0,
  },
  audioLevels: {
    mic: 0,
    system: 0,
  },
  gainSettings: { ...GAIN_DEFAULTS },
  permissions: {
    microphone: false,
    systemAudio: false,
  },
  error: null,
  captureReady: false,
  captureInstance: null,
};

export const useAudioStore = create<AudioStore>((set) => ({
  ...initialState,

  setRecordingState: (recordingState) => set({ recordingState }),

  setAudioLevels: (audioLevels) => set({ audioLevels }),

  setGainSettings: (gainSettings) => set({ gainSettings }),

  setPermissions: (permissions) => set({ permissions }),

  setError: (error) => set({ error }),

  setCaptureReady: (captureReady) => set({ captureReady }),

  setCaptureInstance: (captureInstance) => set({ captureInstance }),

  resetState: () => set(initialState),
}));
