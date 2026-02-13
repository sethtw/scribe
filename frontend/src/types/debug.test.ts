import { describe, it, expect } from 'vitest';
import {
  VADDebugTrace,
  ASRConfidenceTrace,
  DebugModeState,
  DebugModeOptions,
  isVADDebugTrace,
  isASRConfidenceTrace,
  createVADDebugTrace,
  createASRConfidenceTrace,
  VAD_STATE,
} from './debug';

describe('Debug Types', () => {
  describe('VADDebugTrace', () => {
    it('has correct structure', () => {
      const trace: VADDebugTrace = {
        type: 'vad_debug_trace',
        timestamp_start: 0.0,
        timestamp_end: 0.5,
        rms_amplitude: 0.05,
        silero_probability: 0.8,
        threshold: 0.5,
        is_triggered: true,
        current_state: 'speech',
        chunk_id: 1,
      };

      expect(trace.type).toBe('vad_debug_trace');
      expect(trace.silero_probability).toBe(0.8);
      expect(trace.is_triggered).toBe(true);
    });

    it('supports all VAD states', () => {
      expect(VAD_STATE.SILENCE).toBe('silence');
      expect(VAD_STATE.SPEECH).toBe('speech');
      expect(VAD_STATE.TRANSITION).toBe('transition');
    });
  });

  describe('ASRConfidenceTrace', () => {
    it('has correct structure', () => {
      const trace: ASRConfidenceTrace = {
        type: 'asr_confidence_trace',
        segment_id: 'seg-001',
        text: 'Hello world',
        start_time: 0.0,
        end_time: 1.5,
        avg_logprob: -0.5,
        no_speech_prob: 0.1,
        compression_ratio: 1.2,
        is_hallucination: false,
        words: [
          { word: 'Hello', start: 0.0, end: 0.5, probability: 0.95 },
          { word: 'world', start: 0.6, end: 1.0, probability: 0.92 },
        ],
      };

      expect(trace.type).toBe('asr_confidence_trace');
      expect(trace.avg_logprob).toBe(-0.5);
      expect(trace.words).toHaveLength(2);
    });

    it('supports word-level timestamps', () => {
      const trace: ASRConfidenceTrace = {
        type: 'asr_confidence_trace',
        segment_id: 'seg-002',
        text: 'Test',
        start_time: 0.0,
        end_time: 0.5,
        avg_logprob: -0.3,
        no_speech_prob: 0.05,
        compression_ratio: 1.0,
        is_hallucination: false,
        words: [{ word: 'Test', start: 0.0, end: 0.5, probability: 0.98 }],
      };

      expect(trace.words[0].word).toBe('Test');
      expect(trace.words[0].probability).toBe(0.98);
    });
  });

  describe('DebugModeState', () => {
    it('has correct structure', () => {
      const state: DebugModeState = {
        enabled: true,
        options: {
          vad_traces: true,
          asr_confidence: true,
          telemetry: true,
        },
      };

      expect(state.enabled).toBe(true);
      expect(state.options.vad_traces).toBe(true);
    });

    it('allows partial options', () => {
      const state: DebugModeState = {
        enabled: true,
        options: {
          vad_traces: true,
          asr_confidence: false,
          telemetry: false,
        },
      };

      expect(state.options.vad_traces).toBe(true);
      expect(state.options.asr_confidence).toBe(false);
    });
  });

  describe('DebugModeOptions', () => {
    it('has all option fields', () => {
      const options: DebugModeOptions = {
        vad_traces: true,
        asr_confidence: true,
        telemetry: true,
      };

      expect(options.vad_traces).toBe(true);
      expect(options.asr_confidence).toBe(true);
      expect(options.telemetry).toBe(true);
    });
  });

  describe('Type Guards', () => {
    describe('isVADDebugTrace', () => {
      it('returns true for valid VAD trace', () => {
        const trace = {
          type: 'vad_debug_trace',
          timestamp_start: 0.0,
          timestamp_end: 0.5,
          rms_amplitude: 0.05,
          silero_probability: 0.8,
          threshold: 0.5,
          is_triggered: true,
          current_state: 'speech',
          chunk_id: 1,
        };

        expect(isVADDebugTrace(trace)).toBe(true);
      });

      it('returns false for non-VAD trace', () => {
        const trace = {
          type: 'asr_confidence_trace',
          segment_id: 'seg-001',
        };

        expect(isVADDebugTrace(trace)).toBe(false);
      });

      it('returns false for null/undefined', () => {
        expect(isVADDebugTrace(null)).toBe(false);
        expect(isVADDebugTrace(undefined)).toBe(false);
      });
    });

    describe('isASRConfidenceTrace', () => {
      it('returns true for valid ASR trace', () => {
        const trace = {
          type: 'asr_confidence_trace',
          segment_id: 'seg-001',
          text: 'Hello',
          start_time: 0.0,
          end_time: 1.0,
          avg_logprob: -0.5,
          no_speech_prob: 0.1,
          compression_ratio: 1.2,
          is_hallucination: false,
          words: [],
        };

        expect(isASRConfidenceTrace(trace)).toBe(true);
      });

      it('returns false for non-ASR trace', () => {
        const trace = {
          type: 'vad_debug_trace',
          chunk_id: 1,
        };

        expect(isASRConfidenceTrace(trace)).toBe(false);
      });

      it('returns false for null/undefined', () => {
        expect(isASRConfidenceTrace(null)).toBe(false);
        expect(isASRConfidenceTrace(undefined)).toBe(false);
      });
    });
  });

  describe('Factory Functions', () => {
    describe('createVADDebugTrace', () => {
      it('creates trace with default values', () => {
        const trace = createVADDebugTrace({
          timestamp_start: 0.0,
          timestamp_end: 0.5,
          silero_probability: 0.8,
          chunk_id: 1,
        });

        expect(trace.type).toBe('vad_debug_trace');
        expect(trace.silero_probability).toBe(0.8);
        expect(trace.threshold).toBe(0.5); // default
        expect(trace.rms_amplitude).toBe(0); // default
        expect(trace.is_triggered).toBe(true); // probability > threshold
        expect(trace.current_state).toBe('speech'); // probability > threshold
      });

      it('allows override of all fields', () => {
        const trace = createVADDebugTrace({
          timestamp_start: 1.0,
          timestamp_end: 1.5,
          rms_amplitude: 0.1,
          silero_probability: 0.3,
          threshold: 0.6,
          is_triggered: false,
          current_state: 'silence',
          chunk_id: 5,
        });

        expect(trace.rms_amplitude).toBe(0.1);
        expect(trace.threshold).toBe(0.6);
        expect(trace.is_triggered).toBe(false);
        expect(trace.current_state).toBe('silence');
      });
    });

    describe('createASRConfidenceTrace', () => {
      it('creates trace with default values', () => {
        const trace = createASRConfidenceTrace({
          segment_id: 'seg-001',
          text: 'Hello world',
          start_time: 0.0,
          end_time: 1.0,
          avg_logprob: -0.5,
        });

        expect(trace.type).toBe('asr_confidence_trace');
        expect(trace.segment_id).toBe('seg-001');
        expect(trace.no_speech_prob).toBe(0); // default
        expect(trace.compression_ratio).toBe(1.0); // default
        expect(trace.is_hallucination).toBe(false); // default
        expect(trace.words).toEqual([]); // default
      });

      it('allows override of all fields', () => {
        const trace = createASRConfidenceTrace({
          segment_id: 'seg-002',
          text: 'Test',
          start_time: 0.0,
          end_time: 0.5,
          avg_logprob: -1.5,
          no_speech_prob: 0.8,
          compression_ratio: 3.5,
          is_hallucination: true,
          words: [{ word: 'Test', start: 0.0, end: 0.5, probability: 0.3 }],
        });

        expect(trace.no_speech_prob).toBe(0.8);
        expect(trace.compression_ratio).toBe(3.5);
        expect(trace.is_hallucination).toBe(true);
        expect(trace.words).toHaveLength(1);
      });
    });
  });
});
