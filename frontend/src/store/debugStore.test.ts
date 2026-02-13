import { describe, it, expect, beforeEach } from 'vitest';
import { useDebugStore } from './debugStore';
import { VADDebugTrace, ASRConfidenceTrace } from '../types/debug';

describe('debugStore', () => {
  beforeEach(() => {
    // Reset store before each test
    useDebugStore.getState().reset();
  });

  describe('Debug Mode', () => {
    it('starts with debug mode disabled', () => {
      const state = useDebugStore.getState();
      expect(state.debugMode.enabled).toBe(false);
    });

    it('can enable debug mode', () => {
      useDebugStore.getState().setDebugMode(true);
      expect(useDebugStore.getState().debugMode.enabled).toBe(true);
    });

    it('can disable debug mode', () => {
      useDebugStore.getState().setDebugMode(true);
      useDebugStore.getState().setDebugMode(false);
      expect(useDebugStore.getState().debugMode.enabled).toBe(false);
    });

    it('can set debug options', () => {
      useDebugStore.getState().setDebugOptions({
        vad_traces: true,
        asr_confidence: false,
        telemetry: true,
      });
      const options = useDebugStore.getState().debugMode.options;
      expect(options.vad_traces).toBe(true);
      expect(options.asr_confidence).toBe(false);
      expect(options.telemetry).toBe(true);
    });

    it('can update partial debug options', () => {
      useDebugStore.getState().setDebugOptions({ vad_traces: true, asr_confidence: true, telemetry: true });
      useDebugStore.getState().updateDebugOptions({ vad_traces: false });
      const options = useDebugStore.getState().debugMode.options;
      expect(options.vad_traces).toBe(false);
      expect(options.asr_confidence).toBe(true);
    });
  });

  describe('VAD Traces', () => {
    const createVADTrace = (chunk_id: number, silero_probability: number): VADDebugTrace => ({
      type: 'vad_debug_trace',
      timestamp_start: chunk_id * 0.5,
      timestamp_end: (chunk_id + 1) * 0.5,
      rms_amplitude: 0.05,
      silero_probability,
      threshold: 0.5,
      is_triggered: silero_probability > 0.5,
      current_state: silero_probability > 0.5 ? 'speech' : 'silence',
      chunk_id,
    });

    it('starts with empty VAD traces', () => {
      expect(useDebugStore.getState().vadTraces).toHaveLength(0);
    });

    it('can add VAD trace', () => {
      const trace = createVADTrace(1, 0.8);
      useDebugStore.getState().addVADTrace(trace);
      expect(useDebugStore.getState().vadTraces).toHaveLength(1);
      expect(useDebugStore.getState().vadTraces[0].chunk_id).toBe(1);
    });

    it('maintains trace order by chunk_id', () => {
      useDebugStore.getState().addVADTrace(createVADTrace(3, 0.8));
      useDebugStore.getState().addVADTrace(createVADTrace(1, 0.2));
      useDebugStore.getState().addVADTrace(createVADTrace(2, 0.5));

      const traces = useDebugStore.getState().vadTraces;
      expect(traces[0].chunk_id).toBe(1);
      expect(traces[1].chunk_id).toBe(2);
      expect(traces[2].chunk_id).toBe(3);
    });

    it('enforces rolling window (max 120 traces = 60 seconds at 500ms chunks)', () => {
      const maxTraces = 120;
      // Add 150 traces
      for (let i = 0; i < 150; i++) {
        useDebugStore.getState().addVADTrace(createVADTrace(i, 0.5));
      }

      const traces = useDebugStore.getState().vadTraces;
      expect(traces.length).toBe(maxTraces);
      // Should keep the most recent ones (30-149)
      expect(traces[0].chunk_id).toBe(30);
      expect(traces[traces.length - 1].chunk_id).toBe(149);
    });

    it('can clear VAD traces', () => {
      useDebugStore.getState().addVADTrace(createVADTrace(1, 0.8));
      useDebugStore.getState().addVADTrace(createVADTrace(2, 0.9));
      useDebugStore.getState().clearVADTraces();
      expect(useDebugStore.getState().vadTraces).toHaveLength(0);
    });

    it('provides latest VAD trace', () => {
      expect(useDebugStore.getState().latestVADTrace).toBeNull();

      useDebugStore.getState().addVADTrace(createVADTrace(1, 0.3));
      useDebugStore.getState().addVADTrace(createVADTrace(2, 0.8));

      const latest = useDebugStore.getState().latestVADTrace;
      expect(latest?.chunk_id).toBe(2);
      expect(latest?.silero_probability).toBe(0.8);
    });
  });

  describe('ASR Confidence Traces', () => {
    const createASRTrace = (segment_id: string, avg_logprob: number): ASRConfidenceTrace => ({
      type: 'asr_confidence_trace',
      segment_id,
      text: `Text for ${segment_id}`,
      start_time: 0,
      end_time: 1,
      avg_logprob,
      no_speech_prob: 0.1,
      compression_ratio: 1.2,
      is_hallucination: avg_logprob < -1.5,
      words: [],
    });

    it('starts with empty ASR traces', () => {
      expect(useDebugStore.getState().asrTraces).toHaveLength(0);
    });

    it('can add ASR trace', () => {
      const trace = createASRTrace('seg-001', -0.5);
      useDebugStore.getState().addASRTrace(trace);
      expect(useDebugStore.getState().asrTraces).toHaveLength(1);
      expect(useDebugStore.getState().asrTraces[0].segment_id).toBe('seg-001');
    });

    it('enforces rolling window (max 100 segments)', () => {
      const maxTraces = 100;
      for (let i = 0; i < 120; i++) {
        useDebugStore.getState().addASRTrace(createASRTrace(`seg-${i.toString().padStart(3, '0')}`, -0.5));
      }

      const traces = useDebugStore.getState().asrTraces;
      expect(traces.length).toBe(maxTraces);
      // Should keep most recent (20-119)
      expect(traces[0].segment_id).toBe('seg-020');
      expect(traces[traces.length - 1].segment_id).toBe('seg-119');
    });

    it('can clear ASR traces', () => {
      useDebugStore.getState().addASRTrace(createASRTrace('seg-001', -0.5));
      useDebugStore.getState().clearASRTraces();
      expect(useDebugStore.getState().asrTraces).toHaveLength(0);
    });

    it('tracks hallucination count', () => {
      useDebugStore.getState().addASRTrace(createASRTrace('seg-001', -0.3)); // Not hallucination
      useDebugStore.getState().addASRTrace(createASRTrace('seg-002', -2.0)); // Hallucination
      useDebugStore.getState().addASRTrace(createASRTrace('seg-003', -1.8)); // Hallucination

      expect(useDebugStore.getState().hallucinationCount).toBe(2);
    });

    it('provides average confidence', () => {
      useDebugStore.getState().addASRTrace(createASRTrace('seg-001', -0.4));
      useDebugStore.getState().addASRTrace(createASRTrace('seg-002', -0.6));
      useDebugStore.getState().addASRTrace(createASRTrace('seg-003', -0.8));

      // Average of -0.4, -0.6, -0.8 = -0.6
      expect(useDebugStore.getState().averageLogprob).toBeCloseTo(-0.6, 2);
    });
  });

  describe('Export', () => {
    it('can export debug data to JSON', () => {
      useDebugStore.getState().addVADTrace({
        type: 'vad_debug_trace',
        timestamp_start: 0,
        timestamp_end: 0.5,
        rms_amplitude: 0.05,
        silero_probability: 0.8,
        threshold: 0.5,
        is_triggered: true,
        current_state: 'speech',
        chunk_id: 1,
      });

      useDebugStore.getState().addASRTrace({
        type: 'asr_confidence_trace',
        segment_id: 'seg-001',
        text: 'Test',
        start_time: 0,
        end_time: 1,
        avg_logprob: -0.5,
        no_speech_prob: 0.1,
        compression_ratio: 1.2,
        is_hallucination: false,
        words: [],
      });

      const exported = useDebugStore.getState().exportToJSON();
      const parsed = JSON.parse(exported);

      expect(parsed.vadTraces).toHaveLength(1);
      expect(parsed.asrTraces).toHaveLength(1);
      expect(parsed.debugMode).toBeDefined();
      expect(parsed.exportedAt).toBeDefined();
    });
  });

  describe('Reset', () => {
    it('resets all state', () => {
      useDebugStore.getState().setDebugMode(true);
      useDebugStore.getState().addVADTrace({
        type: 'vad_debug_trace',
        timestamp_start: 0,
        timestamp_end: 0.5,
        rms_amplitude: 0.05,
        silero_probability: 0.8,
        threshold: 0.5,
        is_triggered: true,
        current_state: 'speech',
        chunk_id: 1,
      });
      useDebugStore.getState().addASRTrace({
        type: 'asr_confidence_trace',
        segment_id: 'seg-001',
        text: 'Test',
        start_time: 0,
        end_time: 1,
        avg_logprob: -0.5,
        no_speech_prob: 0.1,
        compression_ratio: 1.2,
        is_hallucination: false,
        words: [],
      });

      useDebugStore.getState().reset();

      expect(useDebugStore.getState().debugMode.enabled).toBe(false);
      expect(useDebugStore.getState().vadTraces).toHaveLength(0);
      expect(useDebugStore.getState().asrTraces).toHaveLength(0);
    });
  });
});
