/**
 * Debug types for Pipeline Debugging & Observability Tools.
 *
 * These types correspond to the backend WebSocket message types
 * defined in backend/src/websocket_types.py for debug mode communication.
 */

/**
 * VAD state constants
 */
export const VAD_STATE = {
  SILENCE: 'silence',
  SPEECH: 'speech',
  TRANSITION: 'transition',
} as const;

export type VADState = (typeof VAD_STATE)[keyof typeof VAD_STATE];

/**
 * Word-level timing with confidence
 */
export interface WordTiming {
  word: string;
  start: number;
  end: number;
  probability: number;
}

/**
 * VAD debug trace message from backend.
 *
 * Sent when debug mode is enabled. Contains Silero VAD probability
 * and state information for each audio chunk.
 */
export interface VADDebugTrace {
  type: 'vad_debug_trace';
  /** Start timestamp of the audio chunk (relative to stream start) */
  timestamp_start: number;
  /** End timestamp of the audio chunk */
  timestamp_end: number;
  /** RMS amplitude of the audio chunk (0.0-1.0) */
  rms_amplitude: number;
  /** Silero VAD probability (0.0-1.0) */
  silero_probability: number;
  /** Current VAD threshold */
  threshold: number;
  /** Whether VAD triggered speech detection */
  is_triggered: boolean;
  /** Current state: 'silence', 'speech', or 'transition' */
  current_state: VADState;
  /** Monotonically increasing chunk identifier */
  chunk_id: number;
}

/**
 * ASR confidence trace message from backend.
 *
 * Sent with each transcription segment when debug mode is enabled.
 * Contains Whisper's internal confidence metrics.
 */
export interface ASRConfidenceTrace {
  type: 'asr_confidence_trace';
  /** Unique segment identifier */
  segment_id: string;
  /** Transcribed text */
  text: string;
  /** Start time in seconds */
  start_time: number;
  /** End time in seconds */
  end_time: number;
  /** Average log probability from Whisper (higher = more confident, 0 is max) */
  avg_logprob: number;
  /** Probability that segment contains no speech (0.0-1.0) */
  no_speech_prob: number;
  /** Compression ratio from Whisper (high values indicate repetition/hallucination) */
  compression_ratio: number;
  /** Whether segment is flagged as likely hallucination */
  is_hallucination: boolean;
  /** Word-level timestamps with probabilities */
  words: WordTiming[];
}

/**
 * Options for debug mode.
 */
export interface DebugModeOptions {
  /** Enable VAD debug traces */
  vad_traces: boolean;
  /** Enable ASR confidence traces */
  asr_confidence: boolean;
  /** Enable extended telemetry */
  telemetry: boolean;
}

/**
 * Debug mode state.
 */
export interface DebugModeState {
  /** Whether debug mode is enabled */
  enabled: boolean;
  /** Debug mode options */
  options: DebugModeOptions;
}

/**
 * Type guard for VADDebugTrace
 */
export function isVADDebugTrace(obj: unknown): obj is VADDebugTrace {
  if (obj === null || obj === undefined || typeof obj !== 'object') {
    return false;
  }
  return (obj as VADDebugTrace).type === 'vad_debug_trace';
}

/**
 * Type guard for ASRConfidenceTrace
 */
export function isASRConfidenceTrace(obj: unknown): obj is ASRConfidenceTrace {
  if (obj === null || obj === undefined || typeof obj !== 'object') {
    return false;
  }
  return (obj as ASRConfidenceTrace).type === 'asr_confidence_trace';
}

/**
 * Factory for creating VADDebugTrace with defaults.
 */
export function createVADDebugTrace(
  params: Pick<VADDebugTrace, 'timestamp_start' | 'timestamp_end' | 'silero_probability' | 'chunk_id'> &
    Partial<VADDebugTrace>
): VADDebugTrace {
  const threshold = params.threshold ?? 0.5;
  const isTriggered = params.is_triggered ?? params.silero_probability > threshold;
  const currentState = params.current_state ?? (isTriggered ? 'speech' : 'silence');

  return {
    type: 'vad_debug_trace',
    timestamp_start: params.timestamp_start,
    timestamp_end: params.timestamp_end,
    rms_amplitude: params.rms_amplitude ?? 0,
    silero_probability: params.silero_probability,
    threshold,
    is_triggered: isTriggered,
    current_state: currentState as VADState,
    chunk_id: params.chunk_id,
  };
}

/**
 * Factory for creating ASRConfidenceTrace with defaults.
 */
export function createASRConfidenceTrace(
  params: Pick<ASRConfidenceTrace, 'segment_id' | 'text' | 'start_time' | 'end_time' | 'avg_logprob'> &
    Partial<ASRConfidenceTrace>
): ASRConfidenceTrace {
  return {
    type: 'asr_confidence_trace',
    segment_id: params.segment_id,
    text: params.text,
    start_time: params.start_time,
    end_time: params.end_time,
    avg_logprob: params.avg_logprob,
    no_speech_prob: params.no_speech_prob ?? 0,
    compression_ratio: params.compression_ratio ?? 1.0,
    is_hallucination: params.is_hallucination ?? false,
    words: params.words ?? [],
  };
}
