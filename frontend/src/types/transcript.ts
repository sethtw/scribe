/**
 * Type definitions for transcription and speaker diarization
 * Mirrors backend/src/types.py
 */

export interface TranscriptSegment {
  start: number;
  end: number;
  text: string;
  confidence: number;
}

export interface SpeakerSegment {
  start: number;
  end: number;
  speaker_id: string;
}

/**
 * Stability states for sliding window mode
 * - stable: Text has been confirmed by Local Agreement (won't change)
 * - tentative: Text may still change as more audio is processed
 */
export type StabilityState = 'stable' | 'tentative';

export interface AlignedSegment {
  start: number;
  end: number;
  text: string;
  speaker_id: string;
  confidence: number;
  is_overlap: boolean;
  is_final: boolean;
  /** Stability state from sliding window mode (optional for vad_gated mode) */
  stability?: StabilityState;
}

export type SpeakerMap = Record<string, string>;

export interface TranscriptState {
  confirmedSegments: AlignedSegment[];
  interimSegment: AlignedSegment | null;
  speakerMap: SpeakerMap;
  isConnected: boolean;
}
