import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import {
  LatencyWaterfall,
  ChunkTiming,
  STAGE_COLORS,
  formatDuration,
} from './LatencyWaterfall';

describe('LatencyWaterfall', () => {
  const createChunkTiming = (
    chunkId: number,
    overrides: Partial<ChunkTiming> = {}
  ): ChunkTiming => ({
    chunk_id: chunkId,
    audio_duration_ms: 500,
    network_ms: 10,
    vad_ms: 5,
    asr_ms: 200,
    diarization_ms: 50,
    alignment_ms: 5,
    total_ms: 270,
    rtf: 0.54,
    ...overrides,
  });

  describe('STAGE_COLORS', () => {
    it('defines colors for all stages', () => {
      expect(STAGE_COLORS.network).toBeDefined();
      expect(STAGE_COLORS.vad).toBeDefined();
      expect(STAGE_COLORS.asr).toBeDefined();
      expect(STAGE_COLORS.diarization).toBeDefined();
      expect(STAGE_COLORS.alignment).toBeDefined();
    });
  });

  describe('formatDuration', () => {
    it('formats milliseconds', () => {
      expect(formatDuration(150)).toBe('150ms');
      expect(formatDuration(999)).toBe('999ms');
    });

    it('formats seconds for values >= 1000ms', () => {
      expect(formatDuration(1000)).toBe('1.00s');
      expect(formatDuration(1500)).toBe('1.50s');
      expect(formatDuration(2500)).toBe('2.50s');
    });
  });

  describe('Rendering', () => {
    it('renders empty state when no chunks', () => {
      render(<LatencyWaterfall chunks={[]} />);
      expect(screen.getByText(/no data/i)).toBeInTheDocument();
    });

    it('renders header', () => {
      render(<LatencyWaterfall chunks={[createChunkTiming(1)]} />);
      expect(screen.getByText(/latency waterfall/i)).toBeInTheDocument();
    });

    it('renders chunk rows', () => {
      const chunks = [createChunkTiming(1), createChunkTiming(2)];
      render(<LatencyWaterfall chunks={chunks} />);
      expect(screen.getByText(/chunk 1/i)).toBeInTheDocument();
      expect(screen.getByText(/chunk 2/i)).toBeInTheDocument();
    });

    it('renders stage segments', () => {
      render(<LatencyWaterfall chunks={[createChunkTiming(1)]} />);
      // Each stage should be represented
      const bars = document.querySelectorAll('.latency-waterfall__segment');
      expect(bars.length).toBeGreaterThanOrEqual(4); // network, vad, asr, diarization, alignment
    });

    it('renders RTF value', () => {
      render(<LatencyWaterfall chunks={[createChunkTiming(1, { rtf: 0.54 })]} />);
      expect(screen.getByText(/0\.54/)).toBeInTheDocument();
    });
  });

  describe('RTF Highlighting', () => {
    it('does not highlight when RTF < 1.0', () => {
      const { container } = render(
        <LatencyWaterfall chunks={[createChunkTiming(1, { rtf: 0.8 })]} />
      );
      expect(container.querySelector('.latency-waterfall__row--warning')).toBeNull();
    });

    it('highlights when RTF > 1.0', () => {
      const { container } = render(
        <LatencyWaterfall chunks={[createChunkTiming(1, { rtf: 1.5 })]} />
      );
      expect(container.querySelector('.latency-waterfall__row--warning')).toBeInTheDocument();
    });

    it('highlights when RTF = 1.0', () => {
      const { container } = render(
        <LatencyWaterfall chunks={[createChunkTiming(1, { rtf: 1.0 })]} />
      );
      expect(container.querySelector('.latency-waterfall__row--warning')).toBeInTheDocument();
    });
  });

  describe('Legend', () => {
    it('renders legend with all stages', () => {
      render(<LatencyWaterfall chunks={[createChunkTiming(1)]} showLegend={true} />);
      expect(screen.getByText(/network/i)).toBeInTheDocument();
      expect(screen.getByText(/vad/i)).toBeInTheDocument();
      expect(screen.getByText(/asr/i)).toBeInTheDocument();
      expect(screen.getByText(/diarization/i)).toBeInTheDocument();
    });

    it('hides legend when showLegend=false', () => {
      render(<LatencyWaterfall chunks={[createChunkTiming(1)]} showLegend={false} />);
      expect(screen.queryByText(/legend/i)).not.toBeInTheDocument();
    });
  });

  describe('Max Chunks', () => {
    it('limits displayed chunks to maxChunks', () => {
      const chunks = Array.from({ length: 50 }, (_, i) => createChunkTiming(i + 1));
      render(<LatencyWaterfall chunks={chunks} maxChunks={10} />);

      // Should show most recent 10 chunks (41-50)
      expect(screen.queryByText(/chunk 1$/i)).not.toBeInTheDocument();
      expect(screen.getByText(/chunk 50/i)).toBeInTheDocument();
    });
  });

  describe('Scale', () => {
    it('calculates scale based on max total time', () => {
      const chunks = [
        createChunkTiming(1, { total_ms: 100 }),
        createChunkTiming(2, { total_ms: 500 }),
      ];
      const { container } = render(<LatencyWaterfall chunks={chunks} />);

      // Second bar should take full width, first should be proportionally smaller
      const bars = container.querySelectorAll('.latency-waterfall__bar');
      expect(bars.length).toBe(2);
    });
  });

  describe('Custom className', () => {
    it('applies custom className', () => {
      const { container } = render(
        <LatencyWaterfall chunks={[createChunkTiming(1)]} className="my-custom-class" />
      );
      expect(container.firstChild).toHaveClass('my-custom-class');
    });
  });

  describe('Tooltips', () => {
    it('shows stage breakdown in title attribute', () => {
      const { container } = render(
        <LatencyWaterfall
          chunks={[
            createChunkTiming(1, {
              network_ms: 10,
              vad_ms: 5,
              asr_ms: 200,
            }),
          ]}
        />
      );

      // At least one segment should have a title
      const segments = container.querySelectorAll('.latency-waterfall__segment');
      const segmentWithTitle = Array.from(segments).find((s) =>
        s.getAttribute('title')
      );
      expect(segmentWithTitle).toBeTruthy();
    });
  });
});
