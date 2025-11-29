import { describe, it, expect, beforeEach } from 'vitest';
import { useTelemetryStore, selectRTF, selectIsProcessing, selectErrorCount } from './telemetryStore';
import { createEmptySummary, type TelemetryUpdate } from '../types/telemetry';

describe('telemetryStore', () => {
  beforeEach(() => {
    // Reset store before each test
    useTelemetryStore.getState().reset();
  });

  describe('initial state', () => {
    it('has empty summary', () => {
      const state = useTelemetryStore.getState();
      expect(state.summary.chunks_processed).toBe(0);
      expect(state.summary.real_time_factor).toBe(0);
    });

    it('has empty history', () => {
      const state = useTelemetryStore.getState();
      expect(state.history).toHaveLength(0);
    });

    it('has lastUpdate at 0', () => {
      const state = useTelemetryStore.getState();
      expect(state.lastUpdate).toBe(0);
    });

    it('is enabled by default', () => {
      const state = useTelemetryStore.getState();
      expect(state.isEnabled).toBe(true);
    });
  });

  describe('updateFromServer', () => {
    it('updates summary from telemetry message', () => {
      const update: TelemetryUpdate = {
        type: 'telemetry_update',
        timestamp: 1234567890,
        summary: {
          ...createEmptySummary(),
          chunks_processed: 100,
          real_time_factor: 0.3,
        },
        recent_stages: [],
      };

      useTelemetryStore.getState().updateFromServer(update);

      const state = useTelemetryStore.getState();
      expect(state.summary.chunks_processed).toBe(100);
      expect(state.summary.real_time_factor).toBe(0.3);
    });

    it('updates lastUpdate timestamp', () => {
      const update: TelemetryUpdate = {
        type: 'telemetry_update',
        timestamp: 1234567890,
        summary: createEmptySummary(),
        recent_stages: [],
      };

      useTelemetryStore.getState().updateFromServer(update);

      const state = useTelemetryStore.getState();
      expect(state.lastUpdate).toBe(1234567890);
    });

    it('adds summary to history', () => {
      const update: TelemetryUpdate = {
        type: 'telemetry_update',
        timestamp: 1234567890,
        summary: {
          ...createEmptySummary(),
          chunks_processed: 50,
        },
        recent_stages: [],
      };

      useTelemetryStore.getState().updateFromServer(update);

      const state = useTelemetryStore.getState();
      expect(state.history).toHaveLength(1);
      expect(state.history[0].chunks_processed).toBe(50);
    });

    it('limits history to 60 entries', () => {
      // Add 65 updates
      for (let i = 0; i < 65; i++) {
        const update: TelemetryUpdate = {
          type: 'telemetry_update',
          timestamp: 1000 + i,
          summary: {
            ...createEmptySummary(),
            chunks_processed: i,
          },
          recent_stages: [],
        };
        useTelemetryStore.getState().updateFromServer(update);
      }

      const state = useTelemetryStore.getState();
      expect(state.history).toHaveLength(60);
      // First entry should be chunk 5 (0-4 were evicted)
      expect(state.history[0].chunks_processed).toBe(5);
      // Last entry should be chunk 64
      expect(state.history[59].chunks_processed).toBe(64);
    });
  });

  describe('reset', () => {
    it('clears summary to initial state', () => {
      // Add some data
      useTelemetryStore.getState().updateFromServer({
        type: 'telemetry_update',
        timestamp: 1234567890,
        summary: {
          ...createEmptySummary(),
          chunks_processed: 100,
        },
        recent_stages: [],
      });

      // Reset
      useTelemetryStore.getState().reset();

      const state = useTelemetryStore.getState();
      expect(state.summary.chunks_processed).toBe(0);
      expect(state.history).toHaveLength(0);
      expect(state.lastUpdate).toBe(0);
    });
  });

  describe('setEnabled', () => {
    it('can disable telemetry display', () => {
      useTelemetryStore.getState().setEnabled(false);
      expect(useTelemetryStore.getState().isEnabled).toBe(false);
    });

    it('can re-enable telemetry display', () => {
      useTelemetryStore.getState().setEnabled(false);
      useTelemetryStore.getState().setEnabled(true);
      expect(useTelemetryStore.getState().isEnabled).toBe(true);
    });
  });

  describe('selectors', () => {
    it('selectRTF returns current RTF', () => {
      useTelemetryStore.getState().updateFromServer({
        type: 'telemetry_update',
        timestamp: 1000,
        summary: {
          ...createEmptySummary(),
          real_time_factor: 0.45,
        },
        recent_stages: [],
      });

      const state = useTelemetryStore.getState();
      expect(selectRTF(state)).toBe(0.45);
    });

    it('selectIsProcessing returns true when chunks processed > 0', () => {
      useTelemetryStore.getState().updateFromServer({
        type: 'telemetry_update',
        timestamp: 1000,
        summary: {
          ...createEmptySummary(),
          chunks_processed: 10,
        },
        recent_stages: [],
      });

      const state = useTelemetryStore.getState();
      expect(selectIsProcessing(state)).toBe(true);
    });

    it('selectIsProcessing returns false when no chunks processed', () => {
      const state = useTelemetryStore.getState();
      expect(selectIsProcessing(state)).toBe(false);
    });

    it('selectErrorCount returns error count', () => {
      useTelemetryStore.getState().updateFromServer({
        type: 'telemetry_update',
        timestamp: 1000,
        summary: {
          ...createEmptySummary(),
          error_count: 3,
        },
        recent_stages: [],
      });

      const state = useTelemetryStore.getState();
      expect(selectErrorCount(state)).toBe(3);
    });
  });
});
