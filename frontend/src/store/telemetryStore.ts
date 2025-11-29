import { create } from 'zustand';
import type { TelemetrySummary, TelemetryUpdate } from '../types/telemetry';
import { createEmptySummary } from '../types/telemetry';

/** Maximum number of summaries to keep in history */
const MAX_HISTORY_LENGTH = 60;

/** Telemetry store state */
export interface TelemetryState {
  /** Current telemetry summary from backend */
  summary: TelemetrySummary;

  /** History of recent summaries for trend visualization */
  history: TelemetrySummary[];

  /** Timestamp of last telemetry update */
  lastUpdate: number;

  /** Whether telemetry display is enabled */
  isEnabled: boolean;
}

/** Telemetry store actions */
export interface TelemetryActions {
  /** Update from server telemetry message */
  updateFromServer: (update: TelemetryUpdate) => void;

  /** Reset telemetry state */
  reset: () => void;

  /** Toggle telemetry display */
  setEnabled: (enabled: boolean) => void;
}

/** Combined store type */
export type TelemetryStore = TelemetryState & TelemetryActions;

/** Initial state */
const initialState: TelemetryState = {
  summary: createEmptySummary(),
  history: [],
  lastUpdate: 0,
  isEnabled: true,
};

/**
 * Zustand store for telemetry state.
 *
 * Manages performance telemetry received from the backend, including
 * rolling summary metrics and history for trend visualization.
 */
export const useTelemetryStore = create<TelemetryStore>((set) => ({
  ...initialState,

  updateFromServer: (update: TelemetryUpdate) => {
    set((state) => {
      // Add current summary to history (keeping max length)
      const newHistory = [...state.history, update.summary];
      if (newHistory.length > MAX_HISTORY_LENGTH) {
        newHistory.shift();
      }

      return {
        summary: update.summary,
        history: newHistory,
        lastUpdate: update.timestamp,
      };
    });
  },

  reset: () => {
    set(initialState);
  },

  setEnabled: (enabled: boolean) => {
    set({ isEnabled: enabled });
  },
}));

/**
 * Selector for current RTF (real-time factor).
 */
export const selectRTF = (state: TelemetryStore): number => state.summary.real_time_factor;

/**
 * Selector for whether pipeline is actively processing.
 */
export const selectIsProcessing = (state: TelemetryStore): boolean =>
  state.summary.chunks_processed > 0;

/**
 * Selector for error count.
 */
export const selectErrorCount = (state: TelemetryStore): number => state.summary.error_count;
