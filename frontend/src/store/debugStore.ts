/**
 * Debug Store - Zustand store for pipeline debugging data.
 *
 * Stores VAD debug traces, ASR confidence traces, and debug mode state.
 * Implements rolling windows to prevent memory bloat during long sessions.
 */

import { create } from 'zustand';
import type {
  VADDebugTrace,
  ASRConfidenceTrace,
  DebugModeState,
  DebugModeOptions,
} from '../types/debug';

/** Maximum VAD traces to retain (60 seconds at 500ms chunks) */
const MAX_VAD_TRACES = 120;

/** Maximum ASR traces to retain */
const MAX_ASR_TRACES = 100;

interface DebugStoreState {
  /** Debug mode enabled/disabled and options */
  debugMode: DebugModeState;
  /** Rolling window of VAD debug traces */
  vadTraces: VADDebugTrace[];
  /** Rolling window of ASR confidence traces */
  asrTraces: ASRConfidenceTrace[];

  // Computed values stored in state
  /** Most recent VAD trace (or null if empty) */
  latestVADTrace: VADDebugTrace | null;
  /** Count of hallucination-flagged segments */
  hallucinationCount: number;
  /** Average log probability across ASR traces */
  averageLogprob: number | null;
}

interface DebugStoreActions {
  /** Enable or disable debug mode */
  setDebugMode: (enabled: boolean) => void;
  /** Set all debug options */
  setDebugOptions: (options: DebugModeOptions) => void;
  /** Update partial debug options */
  updateDebugOptions: (options: Partial<DebugModeOptions>) => void;

  /** Add a VAD debug trace (maintains rolling window) */
  addVADTrace: (trace: VADDebugTrace) => void;
  /** Clear all VAD traces */
  clearVADTraces: () => void;

  /** Add an ASR confidence trace (maintains rolling window) */
  addASRTrace: (trace: ASRConfidenceTrace) => void;
  /** Clear all ASR traces */
  clearASRTraces: () => void;

  /** Export all debug data to JSON */
  exportToJSON: () => string;

  /** Reset all state to defaults */
  reset: () => void;
}

type DebugStore = DebugStoreState & DebugStoreActions;

const defaultOptions: DebugModeOptions = {
  vad_traces: false,
  asr_confidence: false,
  telemetry: false,
};

const initialState: DebugStoreState = {
  debugMode: {
    enabled: false,
    options: { ...defaultOptions },
  },
  vadTraces: [],
  asrTraces: [],
  latestVADTrace: null,
  hallucinationCount: 0,
  averageLogprob: null,
};

/** Compute derived values from ASR traces */
function computeASRMetrics(traces: ASRConfidenceTrace[]) {
  const hallucinationCount = traces.filter((t) => t.is_hallucination).length;
  const averageLogprob =
    traces.length > 0
      ? traces.reduce((acc, t) => acc + t.avg_logprob, 0) / traces.length
      : null;
  return { hallucinationCount, averageLogprob };
}

export const useDebugStore = create<DebugStore>((set, get) => ({
  ...initialState,

  // Actions
  setDebugMode: (enabled: boolean) =>
    set((state) => ({
      debugMode: { ...state.debugMode, enabled },
    })),

  setDebugOptions: (options: DebugModeOptions) =>
    set((state) => ({
      debugMode: { ...state.debugMode, options },
    })),

  updateDebugOptions: (partialOptions: Partial<DebugModeOptions>) =>
    set((state) => ({
      debugMode: {
        ...state.debugMode,
        options: { ...state.debugMode.options, ...partialOptions },
      },
    })),

  addVADTrace: (trace: VADDebugTrace) =>
    set((state) => {
      // Insert in order by chunk_id
      const newTraces = [...state.vadTraces, trace].sort(
        (a, b) => a.chunk_id - b.chunk_id
      );

      // Enforce rolling window
      const trimmed =
        newTraces.length > MAX_VAD_TRACES
          ? newTraces.slice(newTraces.length - MAX_VAD_TRACES)
          : newTraces;

      return {
        vadTraces: trimmed,
        latestVADTrace: trimmed.length > 0 ? trimmed[trimmed.length - 1] : null,
      };
    }),

  clearVADTraces: () => set({ vadTraces: [], latestVADTrace: null }),

  addASRTrace: (trace: ASRConfidenceTrace) =>
    set((state) => {
      const newTraces = [...state.asrTraces, trace];

      // Enforce rolling window
      const trimmed =
        newTraces.length > MAX_ASR_TRACES
          ? newTraces.slice(newTraces.length - MAX_ASR_TRACES)
          : newTraces;

      const metrics = computeASRMetrics(trimmed);

      return {
        asrTraces: trimmed,
        ...metrics,
      };
    }),

  clearASRTraces: () =>
    set({ asrTraces: [], hallucinationCount: 0, averageLogprob: null }),

  exportToJSON: () => {
    const state = get();
    return JSON.stringify(
      {
        debugMode: state.debugMode,
        vadTraces: state.vadTraces,
        asrTraces: state.asrTraces,
        hallucinationCount: state.hallucinationCount,
        averageLogprob: state.averageLogprob,
        exportedAt: new Date().toISOString(),
      },
      null,
      2
    );
  },

  reset: () =>
    set({
      ...initialState,
      debugMode: { enabled: false, options: { ...defaultOptions } },
    }),
}));
