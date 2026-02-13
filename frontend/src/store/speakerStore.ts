/**
 * Speaker state management using Zustand
 *
 * Dedicated store for speaker profiles, persisted to localStorage.
 * Source of truth for speaker names, colors, and metadata.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface SpeakerProfile {
  speaker_id: string;
  name: string;
  sample_count: number;
  total_duration: number;
  enrolled: boolean;
  color: string;
}

// Predefined speaker colors (high contrast, accessible)
const SPEAKER_COLORS = [
  '#4A90D9', // Blue
  '#E74C3C', // Red
  '#2ECC71', // Green
  '#F39C12', // Orange
  '#9B59B6', // Purple
  '#1ABC9C', // Teal
  '#E91E63', // Pink
  '#00BCD4', // Cyan
  '#FF9800', // Amber
  '#8BC34A', // Light Green
  '#795548', // Brown
  '#607D8B', // Blue Grey
  '#FF5722', // Deep Orange
  '#3F51B5', // Indigo
  '#CDDC39', // Lime
  '#009688', // Dark Teal
  '#673AB7', // Deep Purple
  '#FFC107', // Yellow
  '#03A9F4', // Light Blue
  '#76FF03', // Light Green Accent
];

/** Generate a deterministic HSL color from a speaker ID string */
function hashColor(speakerId: string): string {
  let hash = 0;
  for (let i = 0; i < speakerId.length; i++) {
    hash = ((hash << 5) - hash + speakerId.charCodeAt(i)) | 0;
  }
  const hue = ((hash % 360) + 360) % 360;
  return `hsl(${hue}, 65%, 55%)`;
}

/** Get a color for a speaker index, falling back to hash for overflow */
function getSpeakerColor(index: number, speakerId: string): string {
  if (index < SPEAKER_COLORS.length) return SPEAKER_COLORS[index];
  return hashColor(speakerId);
}

interface SpeakerStore {
  speakers: Record<string, SpeakerProfile>;

  /** Update or create a speaker from a server update */
  updateSpeaker: (update: {
    speaker_id: string;
    name: string;
    sample_count?: number;
    total_duration?: number;
    enrolled?: boolean;
  }) => void;

  /** Set the full speaker list (from server speaker_list message) */
  setSpeakers: (speakers: Array<{
    speaker_id: string;
    name: string;
    sample_count: number;
    total_duration: number;
    enrolled: boolean;
  }>) => void;

  /** Rename a speaker locally */
  renameSpeaker: (speakerId: string, name: string) => void;

  /** Get display name for a speaker (falls back to speaker_id) */
  getDisplayName: (speakerId: string) => string;

  /** Get color for a speaker */
  getColor: (speakerId: string) => string;

  /** Clear all speakers */
  clearSpeakers: () => void;
}

export const useSpeakerStore = create<SpeakerStore>()(
  persist(
    (set, get) => ({
      speakers: {},

      updateSpeaker: (update) =>
        set((state) => {
          const existing = state.speakers[update.speaker_id];
          const speakerCount = Object.keys(state.speakers).length;
          const color = existing?.color || getSpeakerColor(speakerCount, update.speaker_id);

          return {
            speakers: {
              ...state.speakers,
              [update.speaker_id]: {
                speaker_id: update.speaker_id,
                name: update.name || existing?.name || update.speaker_id,
                sample_count: update.sample_count ?? existing?.sample_count ?? 0,
                total_duration: update.total_duration ?? existing?.total_duration ?? 0,
                enrolled: update.enrolled ?? existing?.enrolled ?? false,
                color,
              },
            },
          };
        }),

      setSpeakers: (speakers) =>
        set((state) => {
          const newSpeakers: Record<string, SpeakerProfile> = {};
          speakers.forEach((s, idx) => {
            const existing = state.speakers[s.speaker_id];
            newSpeakers[s.speaker_id] = {
              speaker_id: s.speaker_id,
              name: s.name || s.speaker_id,
              sample_count: s.sample_count,
              total_duration: s.total_duration,
              enrolled: s.enrolled,
              color: existing?.color || getSpeakerColor(idx, s.speaker_id),
            };
          });
          return { speakers: newSpeakers };
        }),

      renameSpeaker: (speakerId, name) =>
        set((state) => {
          if (!state.speakers[speakerId]) return state;
          return {
            speakers: {
              ...state.speakers,
              [speakerId]: { ...state.speakers[speakerId], name },
            },
          };
        }),

      getDisplayName: (speakerId) => {
        const speaker = get().speakers[speakerId];
        return speaker?.name || speakerId;
      },

      getColor: (speakerId) => {
        const speaker = get().speakers[speakerId];
        if (speaker?.color) return speaker.color;
        // Deterministic fallback based on speaker ID
        const num = parseInt(speakerId.replace('speaker_', ''), 10) || 0;
        return getSpeakerColor(num, speakerId);
      },

      clearSpeakers: () => set({ speakers: {} }),
    }),
    {
      name: 'speaker-storage',
    }
  )
);
