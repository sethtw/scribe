import { describe, it, expect } from 'vitest';
import {
  isTelemetryUpdate,
  createEmptySummary,
  getHealthColor,
  getHealthLabel,
  formatMs,
  getStagePercentages,
  type TelemetrySummary,
  type TelemetryUpdate,
} from './telemetry';

describe('isTelemetryUpdate', () => {
  it('returns true for valid telemetry update', () => {
    const msg: TelemetryUpdate = {
      type: 'telemetry_update',
      timestamp: 1234567890,
      summary: createEmptySummary(),
      recent_stages: [],
    };
    expect(isTelemetryUpdate(msg)).toBe(true);
  });

  it('returns false for non-object', () => {
    expect(isTelemetryUpdate('string')).toBe(false);
    expect(isTelemetryUpdate(null)).toBe(false);
    expect(isTelemetryUpdate(undefined)).toBe(false);
  });

  it('returns false for wrong message type', () => {
    expect(isTelemetryUpdate({ type: 'transcript_segment' })).toBe(false);
  });

  it('returns false for missing timestamp', () => {
    expect(isTelemetryUpdate({ type: 'telemetry_update' })).toBe(false);
  });
});

describe('createEmptySummary', () => {
  it('creates summary with default window', () => {
    const summary = createEmptySummary();
    expect(summary.window_seconds).toBe(30);
    expect(summary.chunks_processed).toBe(0);
    expect(summary.real_time_factor).toBe(0);
  });

  it('creates summary with custom window', () => {
    const summary = createEmptySummary(60);
    expect(summary.window_seconds).toBe(60);
  });

  it('has all fields at zero', () => {
    const summary = createEmptySummary();
    expect(summary.avg_queue_wait_ms).toBe(0);
    expect(summary.avg_processing_ms).toBe(0);
    expect(summary.vad_avg_ms).toBe(0);
    expect(summary.asr_avg_ms).toBe(0);
    expect(summary.error_count).toBe(0);
  });
});

describe('getHealthColor', () => {
  it('returns green for RTF < 0.7', () => {
    expect(getHealthColor(0)).toBe('green');
    expect(getHealthColor(0.5)).toBe('green');
    expect(getHealthColor(0.69)).toBe('green');
  });

  it('returns yellow for RTF 0.7-1.0', () => {
    expect(getHealthColor(0.7)).toBe('yellow');
    expect(getHealthColor(0.9)).toBe('yellow');
    expect(getHealthColor(0.99)).toBe('yellow');
  });

  it('returns red for RTF >= 1.0', () => {
    expect(getHealthColor(1.0)).toBe('red');
    expect(getHealthColor(1.5)).toBe('red');
    expect(getHealthColor(2.0)).toBe('red');
  });
});

describe('getHealthLabel', () => {
  it('returns Idle for RTF 0', () => {
    expect(getHealthLabel(0)).toBe('Idle');
  });

  it('returns Excellent for RTF < 0.7', () => {
    expect(getHealthLabel(0.3)).toBe('Excellent');
    expect(getHealthLabel(0.69)).toBe('Excellent');
  });

  it('returns Good for RTF 0.7-1.0', () => {
    expect(getHealthLabel(0.8)).toBe('Good');
  });

  it('returns Slow for RTF >= 1.0', () => {
    expect(getHealthLabel(1.0)).toBe('Slow');
    expect(getHealthLabel(2.0)).toBe('Slow');
  });
});

describe('formatMs', () => {
  it('formats milliseconds < 1000', () => {
    expect(formatMs(0)).toBe('0ms');
    expect(formatMs(100)).toBe('100ms');
    expect(formatMs(999)).toBe('999ms');
  });

  it('formats seconds >= 1000ms', () => {
    expect(formatMs(1000)).toBe('1.0s');
    expect(formatMs(1500)).toBe('1.5s');
    expect(formatMs(2345)).toBe('2.3s');
  });

  it('rounds milliseconds', () => {
    expect(formatMs(100.6)).toBe('101ms');
  });
});

describe('getStagePercentages', () => {
  it('returns zeros when total is zero', () => {
    const summary = createEmptySummary();
    const pcts = getStagePercentages(summary);
    expect(pcts.vad).toBe(0);
    expect(pcts.asr).toBe(0);
    expect(pcts.diarization).toBe(0);
    expect(pcts.alignment).toBe(0);
  });

  it('calculates correct percentages', () => {
    const summary: TelemetrySummary = {
      ...createEmptySummary(),
      vad_avg_ms: 10,
      asr_avg_ms: 70,
      diarization_avg_ms: 15,
      alignment_avg_ms: 5,
    };
    const pcts = getStagePercentages(summary);
    expect(pcts.vad).toBe(10);
    expect(pcts.asr).toBe(70);
    expect(pcts.diarization).toBe(15);
    expect(pcts.alignment).toBe(5);
  });

  it('percentages sum to 100', () => {
    const summary: TelemetrySummary = {
      ...createEmptySummary(),
      vad_avg_ms: 5,
      asr_avg_ms: 100,
      diarization_avg_ms: 20,
      alignment_avg_ms: 5,
    };
    const pcts = getStagePercentages(summary);
    const total = pcts.vad + pcts.asr + pcts.diarization + pcts.alignment;
    expect(total).toBeCloseTo(100);
  });
});
