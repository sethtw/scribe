/**
 * Transcript state management using Zustand
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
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

export const useTranscriptStore = create<TranscriptStore>()(
  persist(
    (set) => ({
      ...initialState,

      addSegment: (segment) =>
        set((state) => ({
          segments: [...state.segments, segment],
        })),

      updateSpeakerName: (speakerId, name) =>
        set((state) => {
          const newSpeakerMap = {
            ...state.speakerMap,
            [speakerId]: name,
          };
          return { speakerMap: newSpeakerMap };
        }),

      clearTranscript: () =>
        set({
          segments: [],
          // Preserve speaker map across sessions
        }),

      setConnected: (isConnected) => set({ isConnected }),
    }),
    {
      name: 'transcript-storage',
      // Only persist speaker map (not segments or connection status)
      partialize: (state) => ({ speakerMap: state.speakerMap }),
    }
  )
);
