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

export interface AlignedSegment {
  start: number;
  end: number;
  text: string;
  speaker_id: string;
  confidence: number;
  is_overlap: boolean;
  is_final: boolean;
}

export type SpeakerMap = Record<string, string>;

export interface TranscriptState {
  confirmedSegments: AlignedSegment[];
  interimSegment: AlignedSegment | null;
  speakerMap: SpeakerMap;
  isConnected: boolean;
}
