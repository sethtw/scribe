/**
 * Transcript state management using Zustand
 *
 * Stabilized Rolling Buffer Architecture:
 * - confirmedSegments: Finalized, immutable segments (append-only)
 * - interimSegment: Volatile hypothesis (replaced frequently)
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { AlignedSegment, SpeakerMap } from '../types/transcript';

interface TranscriptStore {
  // State - Separated for stability
  confirmedSegments: AlignedSegment[];
  interimSegment: AlignedSegment | null;
  speakerMap: SpeakerMap;
  isConnected: boolean;

  // Actions
  addFinalSegment: (segment: AlignedSegment) => void;
  setInterimSegment: (segment: AlignedSegment | null) => void;
  getAllSegments: () => AlignedSegment[];
  updateSpeakerName: (speakerId: string, name: string) => void;
  clearTranscript: () => void;
  setConnected: (connected: boolean) => void;
}

const initialState = {
  confirmedSegments: [],
  interimSegment: null,
  speakerMap: {},
  isConnected: false,
};

export const useTranscriptStore = create<TranscriptStore>()(
  persist(
    (set, get) => ({
      ...initialState,

      addFinalSegment: (segment) =>
        set((state) => ({
          confirmedSegments: [...state.confirmedSegments, segment],
        })),

      setInterimSegment: (segment) =>
        set({ interimSegment: segment }),

      getAllSegments: () => {
        const state = get();
        if (state.interimSegment) {
          return [...state.confirmedSegments, state.interimSegment];
        }
        return state.confirmedSegments;
      },

      updateSpeakerName: (speakerId, name) =>
        set((state) => ({
          speakerMap: {
            ...state.speakerMap,
            [speakerId]: name,
          },
        })),

      clearTranscript: () =>
        set({
          confirmedSegments: [],
          interimSegment: null,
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
