/**
 * Telemetry types for performance monitoring.
 *
 * Matches backend Python types in src/telemetry_types.py and
 * websocket_types.py TelemetryUpdate message.
 */

/** Valid pipeline stage names */
export type StageName = 'vad' | 'asr' | 'diarization' | 'alignment';

/** Timing metrics for a single pipeline stage */
export interface StageMetrics {
  stage: StageName;
  start_time: number;
  duration_ms: number;
  audio_duration_ms: number;
  success: boolean;
  error?: string;
  rtf: number;
}

/** Rolling summary of telemetry metrics over a time window */
export interface TelemetrySummary {
  window_seconds: number;
  chunks_processed: number;
  avg_queue_wait_ms: number;
  avg_processing_ms: number;
  avg_end_to_end_ms: number;
  real_time_factor: number;
  vad_avg_ms: number;
  asr_avg_ms: number;
  diarization_avg_ms: number;
  alignment_avg_ms: number;
  error_count: number;
  buffer_high_water_mark: number;
  // Model configuration (for runtime visibility)
  model_size?: string;
  device?: string;
  compute_type?: string;
}

/** Telemetry update message from server */
export interface TelemetryUpdate {
  type: 'telemetry_update';
  timestamp: number;
  summary: TelemetrySummary;
  recent_stages: StageMetrics[][];
}

/**
 * Type guard to check if a message is a TelemetryUpdate.
 *
 * @param msg - Message object to check
 * @returns True if msg is a TelemetryUpdate
 */
export function isTelemetryUpdate(msg: unknown): msg is TelemetryUpdate {
  if (typeof msg !== 'object' || msg === null) return false;
  const obj = msg as Record<string, unknown>;
  return obj.type === 'telemetry_update' && typeof obj.timestamp === 'number';
}

/**
 * Create an empty telemetry summary for initial state.
 *
 * @param windowSeconds - Time window for the summary
 * @returns Empty TelemetrySummary with all metrics at zero
 */
export function createEmptySummary(windowSeconds: number = 30): TelemetrySummary {
  return {
    window_seconds: windowSeconds,
    chunks_processed: 0,
    avg_queue_wait_ms: 0,
    avg_processing_ms: 0,
    avg_end_to_end_ms: 0,
    real_time_factor: 0,
    vad_avg_ms: 0,
    asr_avg_ms: 0,
    diarization_avg_ms: 0,
    alignment_avg_ms: 0,
    error_count: 0,
    buffer_high_water_mark: 0,
  };
}

/**
 * Get health status color based on real-time factor.
 *
 * @param rtf - Real-time factor (processing_time / audio_duration)
 * @returns CSS color class name
 */
export function getHealthColor(rtf: number): 'green' | 'yellow' | 'red' {
  if (rtf < 0.7) return 'green';
  if (rtf < 1.0) return 'yellow';
  return 'red';
}

/**
 * Get health status label based on real-time factor.
 *
 * @param rtf - Real-time factor
 * @returns Human-readable health status
 */
export function getHealthLabel(rtf: number): string {
  if (rtf === 0) return 'Idle';
  if (rtf < 0.7) return 'Excellent';
  if (rtf < 1.0) return 'Good';
  return 'Slow';
}

/**
 * Format milliseconds as human-readable string.
 *
 * @param ms - Time in milliseconds
 * @returns Formatted string (e.g., "150ms" or "2.5s")
 */
export function formatMs(ms: number): string {
  if (ms < 1000) return `${Math.round(ms)}ms`;
  return `${(ms / 1000).toFixed(1)}s`;
}

/**
 * Calculate stage percentages for breakdown visualization.
 *
 * @param summary - Telemetry summary
 * @returns Object with stage percentages (0-100)
 */
export function getStagePercentages(summary: TelemetrySummary): Record<StageName, number> {
  const total =
    summary.vad_avg_ms +
    summary.asr_avg_ms +
    summary.diarization_avg_ms +
    summary.alignment_avg_ms;

  if (total === 0) {
    return { vad: 0, asr: 0, diarization: 0, alignment: 0 };
  }

  return {
    vad: (summary.vad_avg_ms / total) * 100,
    asr: (summary.asr_avg_ms / total) * 100,
    diarization: (summary.diarization_avg_ms / total) * 100,
    alignment: (summary.alignment_avg_ms / total) * 100,
  };
}
