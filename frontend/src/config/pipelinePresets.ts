/**
 * Pipeline configuration presets for common use cases
 */

import type { PipelineConfig } from '../types/pipelineConfig';
import { PIPELINE_CONFIG_DEFAULTS } from '../types/pipelineConfig';

export interface PipelinePreset {
  /** Preset identifier */
  id: string;
  /** Display name */
  name: string;
  /** Short description */
  description: string;
  /** Configuration values (merged with defaults) */
  config: Partial<PipelineConfig>;
}

/**
 * Available pipeline presets
 */
export const PIPELINE_PRESETS: PipelinePreset[] = [
  {
    id: 'quality-responsive',
    name: 'Quality Responsive',
    description: 'Optimal balance of quality and responsiveness (recommended)',
    config: {
      interim_interval: 1.0,
      max_interim_duration: 4.0,
      min_silence_to_segment: 0.4,
      max_segment_duration: 8.0,
      inactivity_timeout: 2.0,
      min_speech_duration: 0.5,
    },
  },
  {
    id: 'default',
    name: 'Balanced',
    description: 'Default settings for typical D&D sessions',
    config: {
      // Use all defaults
    },
  },
  {
    id: 'responsive',
    name: 'Responsive',
    description: 'Fast feedback with more frequent interim updates',
    config: {
      interim_interval: 0.75,           // More frequent interim updates
      max_interim_duration: 2.0,        // Shorter interim window
      max_segment_duration: 3.0,        // Shorter segments
      inactivity_timeout: 2.0,          // Faster flush
      min_silence_to_segment: 0.2,      // Quicker sentence breaks
    },
  },
  {
    id: 'stable',
    name: 'Stable',
    description: 'Higher quality output with fewer interim updates',
    config: {
      interim_interval: 3.0,            // Less frequent interim updates
      max_interim_duration: 5.0,        // Longer interim window
      max_segment_duration: 10.0,       // Longer segments
      min_speech_duration: 1.0,         // Longer minimum speech
      min_silence_to_segment: 0.5,      // More context per segment
    },
  },
  {
    id: 'multi-speaker',
    name: 'Multi-Speaker',
    description: 'Optimized for tables with many players',
    config: {
      vad_threshold: 0.4,               // More lenient speech detection
      min_silence_to_segment: 0.2,      // Faster speaker changes
      max_segment_duration: 4.0,        // Shorter segments for speakers
      overlap_threshold: 0.2,           // Better overlap detection
      interim_interval: 1.0,            // Moderate interim updates
    },
  },
  {
    id: 'quiet-room',
    name: 'Quiet Room',
    description: 'For quiet environments with minimal background noise',
    config: {
      vad_threshold: 0.3,               // Very lenient - catch soft speech
      min_speech_duration_ms: 150,      // Catch shorter utterances
      min_silence_duration_ms: 100,     // Faster silence detection
      min_speech_duration: 0.3,         // Transcribe shorter speech
    },
  },
  {
    id: 'noisy-room',
    name: 'Noisy Room',
    description: 'For environments with background noise (music, other players)',
    config: {
      vad_threshold: 0.7,               // Strict - only clear speech
      min_speech_duration_ms: 400,      // Longer speech required
      min_silence_duration_ms: 300,     // Longer silence required
      min_speech_duration: 0.8,         // Longer minimum to transcribe
    },
  },
  {
    id: 'low-latency',
    name: 'Low Latency',
    description: 'Minimize delay for live reaction scenarios',
    config: {
      interim_interval: 0.5,            // Very frequent updates
      max_interim_duration: 1.5,        // Short window
      max_segment_duration: 2.0,        // Very short segments
      inactivity_timeout: 1.5,          // Fast flush
      min_silence_to_segment: 0.15,     // Quick breaks
    },
  },
];

/**
 * Get a preset by ID
 */
export function getPresetById(id: string): PipelinePreset | undefined {
  return PIPELINE_PRESETS.find((preset) => preset.id === id);
}

/**
 * Apply preset to get complete configuration
 */
export function applyPreset(presetId: string): Required<PipelineConfig> {
  const preset = getPresetById(presetId);
  if (!preset) {
    console.warn(`Unknown preset: ${presetId}, using defaults`);
    return { ...PIPELINE_CONFIG_DEFAULTS };
  }

  return {
    ...PIPELINE_CONFIG_DEFAULTS,
    ...preset.config,
  };
}

/**
 * Get default preset ID
 */
export const DEFAULT_PRESET_ID = 'quality-responsive';
