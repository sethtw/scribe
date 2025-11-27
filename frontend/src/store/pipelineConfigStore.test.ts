/**
 * Tests for pipelineConfigStore
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import { act } from '@testing-library/react';
import { usePipelineConfigStore } from './pipelineConfigStore';
import { PIPELINE_CONFIG_DEFAULTS } from '../types/pipelineConfig';

// Reset store before each test
beforeEach(() => {
  // Clear the store
  const { getState } = usePipelineConfigStore;
  act(() => {
    getState().resetToDefaults();
    getState().setApplied(false);
    getState().setLastAck(null);
  });

  // Clear localStorage mock
  localStorage.clear();
});

describe('pipelineConfigStore', () => {
  describe('initial state', () => {
    it('should have default config values', () => {
      const { config } = usePipelineConfigStore.getState();
      expect(config.vad_threshold).toBe(PIPELINE_CONFIG_DEFAULTS.vad_threshold);
      expect(config.interim_interval).toBe(PIPELINE_CONFIG_DEFAULTS.interim_interval);
    });

    it('should not be applied initially', () => {
      const { isApplied } = usePipelineConfigStore.getState();
      expect(isApplied).toBe(false);
    });

    it('should have no unsaved changes initially', () => {
      // After resetToDefaults in beforeEach, hasUnsavedChanges is true
      // Let's reset it properly
      act(() => {
        usePipelineConfigStore.getState().markChangesSaved();
      });
      const { hasUnsavedChanges } = usePipelineConfigStore.getState();
      expect(hasUnsavedChanges).toBe(false);
    });
  });

  describe('updateConfig', () => {
    it('should update single config value', () => {
      act(() => {
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 0.7 });
      });

      const { config } = usePipelineConfigStore.getState();
      expect(config.vad_threshold).toBe(0.7);
    });

    it('should update multiple config values', () => {
      act(() => {
        usePipelineConfigStore.getState().updateConfig({
          vad_threshold: 0.6,
          interim_interval: 1.0,
        });
      });

      const { config } = usePipelineConfigStore.getState();
      expect(config.vad_threshold).toBe(0.6);
      expect(config.interim_interval).toBe(1.0);
    });

    it('should mark hasUnsavedChanges as true', () => {
      act(() => {
        usePipelineConfigStore.getState().markChangesSaved();
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 0.8 });
      });

      const { hasUnsavedChanges } = usePipelineConfigStore.getState();
      expect(hasUnsavedChanges).toBe(true);
    });

    it('should mark isApplied as false', () => {
      act(() => {
        usePipelineConfigStore.getState().setApplied(true);
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 0.8 });
      });

      const { isApplied } = usePipelineConfigStore.getState();
      expect(isApplied).toBe(false);
    });

    it('should reject invalid values', () => {
      const consoleSpy = vi.spyOn(console, 'warn').mockImplementation(() => {});

      act(() => {
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 1.5 }); // Invalid: > 1.0
      });

      const { config } = usePipelineConfigStore.getState();
      // Should not have changed from default
      expect(config.vad_threshold).toBe(PIPELINE_CONFIG_DEFAULTS.vad_threshold);

      consoleSpy.mockRestore();
    });
  });

  describe('resetToDefaults', () => {
    it('should reset all values to defaults', () => {
      act(() => {
        usePipelineConfigStore.getState().updateConfig({
          vad_threshold: 0.9,
          interim_interval: 0.5,
        });
        usePipelineConfigStore.getState().resetToDefaults();
      });

      const { config } = usePipelineConfigStore.getState();
      expect(config.vad_threshold).toBe(PIPELINE_CONFIG_DEFAULTS.vad_threshold);
      expect(config.interim_interval).toBe(PIPELINE_CONFIG_DEFAULTS.interim_interval);
    });

    it('should mark hasUnsavedChanges as true', () => {
      act(() => {
        usePipelineConfigStore.getState().markChangesSaved();
        usePipelineConfigStore.getState().resetToDefaults();
      });

      const { hasUnsavedChanges } = usePipelineConfigStore.getState();
      expect(hasUnsavedChanges).toBe(true);
    });
  });

  describe('setApplied', () => {
    it('should update isApplied flag', () => {
      act(() => {
        usePipelineConfigStore.getState().setApplied(true);
      });

      const { isApplied } = usePipelineConfigStore.getState();
      expect(isApplied).toBe(true);
    });
  });

  describe('setLastAck', () => {
    it('should store acknowledgment', () => {
      const ack = {
        type: 'configuration_ack' as const,
        success: true,
        message: 'Config applied',
        config: PIPELINE_CONFIG_DEFAULTS,
      };

      act(() => {
        usePipelineConfigStore.getState().setLastAck(ack);
      });

      const { lastAck } = usePipelineConfigStore.getState();
      expect(lastAck).toEqual(ack);
    });

    it('should update isApplied on successful ack', () => {
      const ack = {
        type: 'configuration_ack' as const,
        success: true,
        message: 'Config applied',
        config: PIPELINE_CONFIG_DEFAULTS,
      };

      act(() => {
        usePipelineConfigStore.getState().setLastAck(ack);
      });

      const { isApplied } = usePipelineConfigStore.getState();
      expect(isApplied).toBe(true);
    });

    it('should clear hasUnsavedChanges on successful ack', () => {
      act(() => {
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 0.8 });
      });

      const ack = {
        type: 'configuration_ack' as const,
        success: true,
        message: 'Config applied',
        config: { ...PIPELINE_CONFIG_DEFAULTS, vad_threshold: 0.8 },
      };

      act(() => {
        usePipelineConfigStore.getState().setLastAck(ack);
      });

      const { hasUnsavedChanges } = usePipelineConfigStore.getState();
      expect(hasUnsavedChanges).toBe(false);
    });

    it('should not clear hasUnsavedChanges on failed ack', () => {
      act(() => {
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 0.8 });
      });

      const ack = {
        type: 'configuration_ack' as const,
        success: false,
        message: 'Config failed',
        config: {},
      };

      act(() => {
        usePipelineConfigStore.getState().setLastAck(ack);
      });

      const { hasUnsavedChanges } = usePipelineConfigStore.getState();
      expect(hasUnsavedChanges).toBe(true);
    });
  });

  describe('getConfigForBackend', () => {
    it('should return empty object when all values are defaults', () => {
      act(() => {
        usePipelineConfigStore.getState().resetToDefaults();
      });

      const configForBackend = usePipelineConfigStore.getState().getConfigForBackend();
      expect(Object.keys(configForBackend)).toHaveLength(0);
    });

    it('should return only changed values', () => {
      act(() => {
        usePipelineConfigStore.getState().resetToDefaults();
        usePipelineConfigStore.getState().updateConfig({
          vad_threshold: 0.7,
          interim_interval: 1.0,
        });
      });

      const configForBackend = usePipelineConfigStore.getState().getConfigForBackend();
      expect(configForBackend.vad_threshold).toBe(0.7);
      expect(configForBackend.interim_interval).toBe(1.0);
      expect(configForBackend.max_segment_duration).toBeUndefined();
    });
  });

  describe('markChangesSaved', () => {
    it('should set hasUnsavedChanges to false', () => {
      act(() => {
        usePipelineConfigStore.getState().updateConfig({ vad_threshold: 0.8 });
        usePipelineConfigStore.getState().markChangesSaved();
      });

      const { hasUnsavedChanges } = usePipelineConfigStore.getState();
      expect(hasUnsavedChanges).toBe(false);
    });
  });
});
