/**
 * Transcript state management using Zustand
 */

import { create } from 'zustand';
import type { AlignedSegment, SpeakerMap } from '../types/transcript';

interface TranscriptStore {
  // State
  segments: AlignedSegment[];
  speakerMap: SpeakerMap;
  isConnected: boolean;

  // Actions
  addSegment: (segment: AlignedSegment) => void;
  updateSpeakerName: (speakerId: string, name: string) => void;
  clearTranscript: () => void;
  setConnected: (connected: boolean) => void;
}

const initialState = {
  segments: [],
  speakerMap: {},
  isConnected: false,
};

export const useTranscriptStore = create<TranscriptStore>((set) => ({
  ...initialState,

  addSegment: (segment) =>
    set((state) => ({
      segments: [...state.segments, segment],
    })),

  updateSpeakerName: (speakerId, name) =>
    set((state) => ({
      speakerMap: {
        ...state.speakerMap,
        [speakerId]: name,
      },
    })),

  clearTranscript: () =>
    set({
      segments: [],
      speakerMap: {},
    }),

  setConnected: (isConnected) => set({ isConnected }),
}));
