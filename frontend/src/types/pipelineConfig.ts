/**
 * Type definitions for pipeline configuration
 *
 * Mirrors backend src/types.py PipelineConfig for frontend-backend sync.
 */

/**
 * VAD (Voice Activity Detection) configuration
 */
export interface VADConfig {
  /** Speech detection confidence threshold (0.0-1.0, higher = stricter) */
  vad_threshold: number;
  /** Minimum speech duration to trigger processing (50-1000 ms) */
  min_speech_duration_ms: number;
  /** Silence duration to trigger buffer decode (50-500 ms) */
  min_silence_duration_ms: number;
}

/**
 * Timing configuration for speech segmentation
 */
export interface TimingConfig {
  /** Seconds of silence to end speech segment (0.1-2.0) */
  min_silence_to_segment: number;
  /** Minimum speech length to transcribe (0.1-3.0 seconds) */
  min_speech_duration: number;
  /** Force transcription after N seconds (2.0-30.0) */
  max_segment_duration: number;
}

/**
 * Interim update configuration
 */
export interface InterimConfig {
  /** Flush pending audio after N seconds silence (1.0-10.0) */
  inactivity_timeout: number;
  /** Seconds between interim updates during speech (0.5-5.0) */
  interim_interval: number;
  /** Cap interim transcription window (1.0-10.0 seconds) */
  max_interim_duration: number;
}

/**
 * Complete pipeline configuration
 * All parameters are optional - missing values use backend defaults
 */
export interface PipelineConfig {
  // VAD Configuration
  vad_threshold?: number;
  min_speech_duration_ms?: number;
  min_silence_duration_ms?: number;

  // Timing Configuration
  min_silence_to_segment?: number;
  min_speech_duration?: number;
  max_segment_duration?: number;

  // Interim Update Configuration
  inactivity_timeout?: number;
  interim_interval?: number;
  max_interim_duration?: number;

  // Buffer Configuration
  max_buffer_seconds?: number;

  // Diarization Configuration
  overlap_threshold?: number;
}

/**
 * Default pipeline configuration values (matching backend defaults)
 */
export const PIPELINE_CONFIG_DEFAULTS: Required<PipelineConfig> = {
  // VAD defaults
  vad_threshold: 0.5,
  min_speech_duration_ms: 250,
  min_silence_duration_ms: 200,

  // Timing defaults
  min_silence_to_segment: 0.3,
  min_speech_duration: 0.5,
  max_segment_duration: 5.0,

  // Interim defaults
  inactivity_timeout: 3.0,
  interim_interval: 1.5,
  max_interim_duration: 3.0,

  // Buffer defaults
  max_buffer_seconds: 30,

  // Diarization defaults
  overlap_threshold: 0.3,
};

/**
 * Configuration parameter ranges for validation and UI sliders
 */
export const PIPELINE_CONFIG_RANGES = {
  vad_threshold: { min: 0.0, max: 1.0, step: 0.05 },
  min_speech_duration_ms: { min: 50, max: 1000, step: 50 },
  min_silence_duration_ms: { min: 50, max: 500, step: 25 },
  min_silence_to_segment: { min: 0.1, max: 2.0, step: 0.1 },
  min_speech_duration: { min: 0.1, max: 3.0, step: 0.1 },
  max_segment_duration: { min: 2.0, max: 30.0, step: 1.0 },
  inactivity_timeout: { min: 1.0, max: 10.0, step: 0.5 },
  interim_interval: { min: 0.5, max: 5.0, step: 0.25 },
  max_interim_duration: { min: 1.0, max: 10.0, step: 0.5 },
  max_buffer_seconds: { min: 10, max: 60, step: 5 },
  overlap_threshold: { min: 0.1, max: 0.9, step: 0.05 },
} as const;

/**
 * Human-readable labels for config parameters
 */
export const PIPELINE_CONFIG_LABELS: Record<keyof PipelineConfig, string> = {
  vad_threshold: 'VAD Threshold',
  min_speech_duration_ms: 'Min Speech Duration (ms)',
  min_silence_duration_ms: 'Min Silence Duration (ms)',
  min_silence_to_segment: 'Silence to End Segment (s)',
  min_speech_duration: 'Min Speech to Transcribe (s)',
  max_segment_duration: 'Max Segment Duration (s)',
  inactivity_timeout: 'Inactivity Timeout (s)',
  interim_interval: 'Interim Update Interval (s)',
  max_interim_duration: 'Max Interim Duration (s)',
  max_buffer_seconds: 'Max Buffer Size (s)',
  overlap_threshold: 'Speaker Overlap Threshold',
};

/**
 * Detailed descriptions for config parameters (for tooltips)
 */
export const PIPELINE_CONFIG_DESCRIPTIONS: Record<keyof PipelineConfig, string> = {
  vad_threshold: 'Speech detection confidence threshold. Higher values are stricter, reducing false positives but potentially missing quiet speech.',
  min_speech_duration_ms: 'Minimum duration of continuous speech required before processing. Lower values are more responsive but may capture non-speech sounds.',
  min_silence_duration_ms: 'Duration of silence required to trigger buffer processing. Lower values create faster responses but may split sentences.',
  min_silence_to_segment: 'Duration of silence that ends a speech segment. Lower values create more segments; higher values keep related speech together.',
  min_speech_duration: 'Minimum speech length required to trigger transcription. Filters out very short sounds.',
  max_segment_duration: 'Maximum time before forcing transcription, even if speech continues. Lower values give faster feedback.',
  inactivity_timeout: 'Time without speech before flushing any pending audio. Ensures transcripts are delivered even in quiet moments.',
  interim_interval: 'How often to send interim (in-progress) transcripts during continuous speech. Lower values show more real-time progress.',
  max_interim_duration: 'Maximum audio window for interim transcripts. Limits how much is re-transcribed for each interim update.',
  max_buffer_seconds: 'Maximum audio buffer size before dropping old data. Increase for long uninterrupted speech.',
  overlap_threshold: 'Minimum overlap ratio to detect multiple speakers talking simultaneously.',
};

/**
 * WebSocket message type for sending configuration to backend
 */
export interface ConfigurationMessage {
  type: 'configuration';
  config: Partial<PipelineConfig>;
  apply_immediately: boolean;
}

/**
 * WebSocket message type for configuration acknowledgment from backend
 */
export interface ConfigurationAck {
  type: 'configuration_ack';
  success: boolean;
  message: string;
  config: PipelineConfig;
}

/**
 * Validate a pipeline config value is within range
 */
export function validateConfigValue(
  key: keyof typeof PIPELINE_CONFIG_RANGES,
  value: number
): { valid: boolean; error?: string } {
  const range = PIPELINE_CONFIG_RANGES[key];
  if (value < range.min || value > range.max) {
    return {
      valid: false,
      error: `${PIPELINE_CONFIG_LABELS[key]} must be between ${range.min} and ${range.max}`,
    };
  }
  return { valid: true };
}

/**
 * Validate entire pipeline config
 */
export function validatePipelineConfig(
  config: Partial<PipelineConfig>
): { valid: boolean; errors: string[] } {
  const errors: string[] = [];

  for (const [key, value] of Object.entries(config)) {
    if (value !== undefined && key in PIPELINE_CONFIG_RANGES) {
      const result = validateConfigValue(
        key as keyof typeof PIPELINE_CONFIG_RANGES,
        value as number
      );
      if (!result.valid && result.error) {
        errors.push(result.error);
      }
    }
  }

  return { valid: errors.length === 0, errors };
}

/**
 * Merge partial config with defaults to get complete config
 */
export function mergeWithDefaults(config: Partial<PipelineConfig>): Required<PipelineConfig> {
  return { ...PIPELINE_CONFIG_DEFAULTS, ...config };
}
