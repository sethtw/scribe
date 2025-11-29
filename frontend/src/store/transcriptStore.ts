/**
 * Transcript state management using Zustand
 *
 * Source-of-Truth Architecture:
 * - Backend is the authoritative source for transcript segments
 * - When new segments arrive, they REPLACE any overlapping existing segments
 * - Backend tracks audio frame positions, ensuring no re-transcription
 * - Frontend displays whatever the backend sends as the final truth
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
  confirmedSegments: [] as AlignedSegment[],
  interimSegment: null as AlignedSegment | null,
  speakerMap: {} as SpeakerMap,
  isConnected: false,
};

// Minimum overlap required to consider segments as overlapping (500ms)
// This prevents adjacent segments from being considered overlapping
const MIN_OVERLAP_THRESHOLD = 0.5;

/**
 * Check if two time ranges significantly overlap.
 * Adjacent segments (end1 == start2) are NOT considered overlapping.
 * Only truly overlapping segments (sharing >500ms) trigger replacement.
 */
function rangesOverlap(
  start1: number,
  end1: number,
  start2: number,
  end2: number
): boolean {
  // Calculate actual overlap
  const overlapStart = Math.max(start1, start2);
  const overlapEnd = Math.min(end1, end2);
  const overlapDuration = overlapEnd - overlapStart;

  // Only consider overlapping if they share significant time
  return overlapDuration > MIN_OVERLAP_THRESHOLD;
}

export const useTranscriptStore = create<TranscriptStore>()(
  persist(
    (set, get) => ({
      ...initialState,

      addFinalSegment: (segment) =>
        set((state) => {
          const incomingText = segment.text.trim();

          // Skip empty segments
          if (!incomingText) {
            return state;
          }

          const segmentStart = segment.start;
          const segmentEnd = segment.end;
          const incomingStability = segment.stability || 'stable';

          // Stability-aware replacement logic:
          // - STABLE segments are NEVER replaced once added (they're committed)
          // - TENTATIVE segments can be replaced by any new segment
          // - New STABLE segments just append (no overlap replacement)

          // Separate existing segments into stable (protected) and tentative (replaceable)
          const stableSegments = state.confirmedSegments.filter(
            (existing) => existing.stability === 'stable'
          );
          const tentativeSegments = state.confirmedSegments.filter(
            (existing) => existing.stability !== 'stable'
          );

          // Check for overlap with stable segments - if overlap with stable, skip this segment
          // (stable text should never change, so don't add duplicate overlapping content)
          const overlapsWithStable = stableSegments.some((existing) =>
            rangesOverlap(existing.start, existing.end, segmentStart, segmentEnd)
          );

          if (overlapsWithStable && incomingStability === 'stable') {
            // New stable segment overlaps with existing stable - likely a duplicate, skip it
            console.log('[Stability] Skipping duplicate stable segment:', {
              start: segmentStart.toFixed(2),
              end: segmentEnd.toFixed(2),
              text: incomingText.slice(0, 50),
            });
            return state;
          }

          // For tentative segments: replace any overlapping tentative segments
          const nonOverlappingTentative = tentativeSegments.filter(
            (existing) => !rangesOverlap(existing.start, existing.end, segmentStart, segmentEnd)
          );

          const replacedCount = tentativeSegments.length - nonOverlappingTentative.length;

          if (replacedCount > 0) {
            console.log('[Stability] Replacing', replacedCount, 'tentative segment(s):', {
              newSegment: { start: segmentStart.toFixed(2), end: segmentEnd.toFixed(2), stability: incomingStability },
              text: incomingText.slice(0, 50),
            });
          } else {
            console.log('[Transcript] Adding segment:', {
              start: segmentStart.toFixed(2),
              end: segmentEnd.toFixed(2),
              stability: incomingStability,
              text: incomingText.slice(0, 50),
            });
          }

          // Combine: all stable segments + non-overlapping tentative + new segment
          const updatedSegments = [...stableSegments, ...nonOverlappingTentative, segment]
            .sort((a, b) => a.start - b.start);

          return {
            confirmedSegments: updatedSegments,
          };
        }),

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
