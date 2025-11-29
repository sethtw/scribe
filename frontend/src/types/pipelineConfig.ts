/**
 * Type definitions for pipeline configuration
 *
 * Mirrors backend src/types.py PipelineConfig for frontend-backend sync.
 */

/**
 * Valid Whisper model sizes
 */
export const VALID_MODEL_SIZES = [
  'tiny.en',
  'base.en',
  'small.en',
  'medium.en',
  'large-v2',
  'large-v3',
] as const;

export type ModelSize = (typeof VALID_MODEL_SIZES)[number];

/**
 * Valid compute devices
 */
export const VALID_DEVICES = ['auto', 'cuda', 'cpu'] as const;
export type DeviceType = (typeof VALID_DEVICES)[number];

/**
 * Valid compute types (quantization)
 */
export const VALID_COMPUTE_TYPES = ['int8', 'float16', 'float32'] as const;
export type ComputeType = (typeof VALID_COMPUTE_TYPES)[number];

/**
 * Valid inference modes
 */
export const VALID_INFERENCE_MODES = ['vad_gated', 'sliding_window', 'batch_30s'] as const;
export type InferenceMode = (typeof VALID_INFERENCE_MODES)[number];

/**
 * Model configuration for ASR
 */
export interface ModelConfig {
  /** Whisper model size (tiny.en, base.en, small.en, medium.en, large-v2, large-v3) */
  model_size: ModelSize;
  /** Compute device (auto, cuda, cpu) */
  device: DeviceType;
  /** Quantization type (int8, float16, float32) */
  compute_type: ComputeType;
}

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
  /** Padding around speech segments (0-200 ms) */
  speech_pad_ms: number;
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
 * Sliding window / Local Agreement configuration
 * For improved transcription stability
 */
export interface SlidingWindowConfig {
  /** Inference mode: vad_gated (default) or sliding_window */
  inference_mode: InferenceMode;
  /** Seconds between sliding window inferences (1.0-5.0) */
  inference_step_seconds: number;
  /** Duration of audio window to transcribe (5.0-15.0 seconds) */
  transcription_window_seconds: number;
  /** Minimum window for initial output - progressive window (1.0-8.0 seconds) */
  min_window_seconds: number;
  /** Audio context to retain after transcription (1.0-5.0 seconds) */
  context_retention_seconds: number;
  /** Safety margin - don't commit words within this time of window end (0.5-3.0 seconds) */
  stability_margin_seconds: number;
  /** Minimum hypotheses that must agree for stable text (1-5) */
  min_hypotheses_for_stability: number;
}

/**
 * Complete pipeline configuration
 * All parameters are optional - missing values use backend defaults
 */
export interface PipelineConfig {
  // Model Configuration
  model_size?: ModelSize;
  device?: DeviceType;
  compute_type?: ComputeType;

  // VAD Configuration
  vad_threshold?: number;
  min_speech_duration_ms?: number;
  min_silence_duration_ms?: number;
  speech_pad_ms?: number;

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

  // Sliding Window / Local Agreement Configuration
  inference_mode?: InferenceMode;
  inference_step_seconds?: number;
  transcription_window_seconds?: number;
  min_window_seconds?: number;
  context_retention_seconds?: number;
  stability_margin_seconds?: number;
  min_hypotheses_for_stability?: number;
}

/**
 * Default pipeline configuration values (matching backend defaults)
 */
export const PIPELINE_CONFIG_DEFAULTS: Required<PipelineConfig> = {
  // Model defaults
  model_size: 'base.en',
  device: 'auto',
  compute_type: 'int8',

  // VAD defaults
  vad_threshold: 0.5,
  min_speech_duration_ms: 250,
  min_silence_duration_ms: 200,
  speech_pad_ms: 30,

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

  // Sliding Window / Local Agreement defaults
  inference_mode: 'vad_gated',
  inference_step_seconds: 2.0,
  transcription_window_seconds: 8.0,
  min_window_seconds: 3.0,
  context_retention_seconds: 2.0,
  stability_margin_seconds: 1.0,
  min_hypotheses_for_stability: 2,
};

/**
 * Configuration parameter ranges for validation and UI sliders
 */
export const PIPELINE_CONFIG_RANGES = {
  vad_threshold: { min: 0.0, max: 1.0, step: 0.05 },
  min_speech_duration_ms: { min: 50, max: 1000, step: 50 },
  min_silence_duration_ms: { min: 50, max: 500, step: 25 },
  speech_pad_ms: { min: 0, max: 200, step: 10 },
  min_silence_to_segment: { min: 0.1, max: 2.0, step: 0.1 },
  min_speech_duration: { min: 0.1, max: 3.0, step: 0.1 },
  max_segment_duration: { min: 2.0, max: 30.0, step: 1.0 },
  inactivity_timeout: { min: 1.0, max: 10.0, step: 0.5 },
  interim_interval: { min: 0.5, max: 5.0, step: 0.25 },
  max_interim_duration: { min: 1.0, max: 10.0, step: 0.5 },
  max_buffer_seconds: { min: 10, max: 60, step: 5 },
  overlap_threshold: { min: 0.1, max: 0.9, step: 0.05 },
  // Sliding window ranges
  inference_step_seconds: { min: 1.0, max: 5.0, step: 0.5 },
  transcription_window_seconds: { min: 5.0, max: 15.0, step: 1.0 },
  min_window_seconds: { min: 1.0, max: 8.0, step: 0.5 },
  context_retention_seconds: { min: 1.0, max: 5.0, step: 0.5 },
  stability_margin_seconds: { min: 0.5, max: 3.0, step: 0.25 },
  min_hypotheses_for_stability: { min: 1, max: 5, step: 1 },
} as const;

/**
 * Human-readable labels for config parameters
 */
export const PIPELINE_CONFIG_LABELS: Record<keyof PipelineConfig, string> = {
  // Model labels
  model_size: 'Model Size',
  device: 'Compute Device',
  compute_type: 'Quantization',
  // VAD labels
  vad_threshold: 'VAD Threshold',
  min_speech_duration_ms: 'Min Speech Duration (ms)',
  min_silence_duration_ms: 'Min Silence Duration (ms)',
  speech_pad_ms: 'Speech Padding (ms)',
  // Timing labels
  min_silence_to_segment: 'Silence to End Segment (s)',
  min_speech_duration: 'Min Speech to Transcribe (s)',
  max_segment_duration: 'Max Segment Duration (s)',
  // Interim labels
  inactivity_timeout: 'Inactivity Timeout (s)',
  interim_interval: 'Interim Update Interval (s)',
  max_interim_duration: 'Max Interim Duration (s)',
  // Buffer labels
  max_buffer_seconds: 'Max Buffer Size (s)',
  // Diarization labels
  overlap_threshold: 'Speaker Overlap Threshold',
  // Sliding window labels
  inference_mode: 'Inference Mode',
  inference_step_seconds: 'Inference Step (s)',
  transcription_window_seconds: 'Transcription Window (s)',
  min_window_seconds: 'Min Initial Window (s)',
  context_retention_seconds: 'Context Retention (s)',
  stability_margin_seconds: 'Stability Margin (s)',
  min_hypotheses_for_stability: 'Min Hypotheses for Stability',
};

/**
 * Detailed descriptions for config parameters (for tooltips)
 */
export const PIPELINE_CONFIG_DESCRIPTIONS: Record<keyof PipelineConfig, string> = {
  // Model descriptions
  model_size: 'Whisper model size. Larger models are more accurate but slower and use more memory. base.en is recommended for real-time D&D sessions.',
  device: 'Compute device for inference. "auto" selects GPU if available. CPU is viable for real-time with base.en model.',
  compute_type: 'Model quantization. int8 uses less memory with minimal quality loss. float16 for GPU, float32 for highest accuracy.',
  // VAD descriptions
  vad_threshold: 'Speech detection confidence threshold. Higher values are stricter, reducing false positives but potentially missing quiet speech.',
  min_speech_duration_ms: 'Minimum duration of continuous speech required before processing. Lower values are more responsive but may capture non-speech sounds.',
  min_silence_duration_ms: 'Duration of silence required to trigger buffer processing. Lower values create faster responses but may split sentences.',
  speech_pad_ms: 'Extra padding added around detected speech segments. Helps capture word beginnings and endings that VAD might miss.',
  // Timing descriptions
  min_silence_to_segment: 'Duration of silence that ends a speech segment. Lower values create more segments; higher values keep related speech together.',
  min_speech_duration: 'Minimum speech length required to trigger transcription. Filters out very short sounds.',
  max_segment_duration: 'Maximum time before forcing transcription, even if speech continues. Lower values give faster feedback.',
  // Interim descriptions
  inactivity_timeout: 'Time without speech before flushing any pending audio. Ensures transcripts are delivered even in quiet moments.',
  interim_interval: 'How often to send interim (in-progress) transcripts during continuous speech. Lower values show more real-time progress.',
  max_interim_duration: 'Maximum audio window for interim transcripts. Limits how much is re-transcribed for each interim update.',
  // Buffer descriptions
  max_buffer_seconds: 'Maximum audio buffer size before dropping old data. Increase for long uninterrupted speech.',
  // Diarization descriptions
  overlap_threshold: 'Minimum overlap ratio to detect multiple speakers talking simultaneously.',
  // Sliding window descriptions
  inference_mode: 'Processing mode. "vad_gated" uses VAD to trigger transcription. "sliding_window" transcribes periodically with Local Agreement for stability. "batch_30s" accumulates 30s of audio for optimal Whisper accuracy (high latency).',
  inference_step_seconds: 'How often to run transcription in sliding window mode. Lower = more responsive but more compute.',
  transcription_window_seconds: 'Duration of audio to transcribe each step. Longer = more context but more compute.',
  min_window_seconds: 'Minimum audio needed for initial output (progressive window). Lower = faster first output but less context.',
  context_retention_seconds: 'Audio to keep after transcription for overlap verification.',
  stability_margin_seconds: 'Never commit text within this time of the window end. Prevents edge word flipping.',
  min_hypotheses_for_stability: 'Number of consecutive hypotheses that must agree before text is marked stable.',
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
