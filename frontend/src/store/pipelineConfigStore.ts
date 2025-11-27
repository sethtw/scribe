/**
 * Pipeline configuration state management using Zustand
 *
 * Manages pipeline settings with localStorage persistence for user preferences.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type {
  PipelineConfig,
  ConfigurationAck,
} from '../types/pipelineConfig';
import {
  PIPELINE_CONFIG_DEFAULTS,
  validatePipelineConfig,
} from '../types/pipelineConfig';

interface PipelineConfigState {
  // Current configuration (what's shown in UI)
  config: Required<PipelineConfig>;

  // Whether config has been sent to backend
  isApplied: boolean;

  // Last acknowledgment from backend (null if never sent)
  lastAck: ConfigurationAck | null;

  // Whether there are unsaved changes
  hasUnsavedChanges: boolean;

  // Actions
  updateConfig: (updates: Partial<PipelineConfig>) => void;
  resetToDefaults: () => void;
  setApplied: (applied: boolean) => void;
  setLastAck: (ack: ConfigurationAck | null) => void;
  markChangesSaved: () => void;
  getConfigForBackend: () => Partial<PipelineConfig>;
}

/**
 * Compare two configs to see if they differ from defaults
 */
function getChangedValues(
  config: Required<PipelineConfig>
): Partial<PipelineConfig> {
  const changes: Partial<PipelineConfig> = {};

  for (const [key, value] of Object.entries(config)) {
    const defaultValue = PIPELINE_CONFIG_DEFAULTS[key as keyof PipelineConfig];
    if (value !== defaultValue) {
      (changes as Record<string, unknown>)[key] = value;
    }
  }

  return changes;
}

export const usePipelineConfigStore = create<PipelineConfigState>()(
  persist(
    (set, get) => ({
      // Initial state
      config: { ...PIPELINE_CONFIG_DEFAULTS },
      isApplied: false,
      lastAck: null,
      hasUnsavedChanges: false,

      // Update one or more config values
      updateConfig: (updates) => {
        const { config } = get();
        const newConfig = { ...config, ...updates };

        // Validate the new config
        const validation = validatePipelineConfig(newConfig);
        if (!validation.valid) {
          console.warn('Invalid config update:', validation.errors);
          return;
        }

        set({
          config: newConfig,
          hasUnsavedChanges: true,
          isApplied: false,
        });
      },

      // Reset all values to defaults
      resetToDefaults: () => {
        set({
          config: { ...PIPELINE_CONFIG_DEFAULTS },
          hasUnsavedChanges: true,
          isApplied: false,
        });
      },

      // Mark config as applied/sent to backend
      setApplied: (applied) => {
        set({ isApplied: applied });
      },

      // Store backend acknowledgment
      setLastAck: (ack) => {
        set({
          lastAck: ack,
          isApplied: ack?.success ?? false,
          hasUnsavedChanges: ack?.success ? false : get().hasUnsavedChanges,
        });
      },

      // Mark changes as saved (after successful send)
      markChangesSaved: () => {
        set({ hasUnsavedChanges: false });
      },

      // Get config for sending to backend (only non-default values)
      getConfigForBackend: () => {
        const { config } = get();
        return getChangedValues(config);
      },
    }),
    {
      name: 'scribe-pipeline-config',
      // Only persist the config values, not status flags
      partialize: (state) => ({
        config: state.config,
      }),
    }
  )
);

/**
 * Hook to get just the current config
 */
export function useCurrentConfig(): Required<PipelineConfig> {
  return usePipelineConfigStore((state) => state.config);
}

/**
 * Hook to check if config has unsaved changes
 */
export function useHasUnsavedChanges(): boolean {
  return usePipelineConfigStore((state) => state.hasUnsavedChanges);
}

/**
 * Hook to get the config ready for backend
 */
export function useConfigForBackend(): () => Partial<PipelineConfig> {
  return usePipelineConfigStore((state) => state.getConfigForBackend);
}
