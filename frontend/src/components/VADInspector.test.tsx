import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { VADInspector, VADRegion, VAD_COLORS } from './VADInspector';
import { VADDebugTrace } from '../types/debug';

// Mock wavesurfer.js - it requires browser APIs not available in jsdom
vi.mock('wavesurfer.js', () => ({
  default: {
    create: vi.fn(() => ({
      on: vi.fn(),
      load: vi.fn(),
      loadBlob: vi.fn(),
      play: vi.fn(),
      pause: vi.fn(),
      stop: vi.fn(),
      destroy: vi.fn(),
      getCurrentTime: vi.fn(() => 0),
      getDuration: vi.fn(() => 10),
      isPlaying: vi.fn(() => false),
      setOptions: vi.fn(),
      getWrapper: vi.fn(() => document.createElement('div')),
    })),
  },
}));

describe('VADInspector', () => {
  const createVADTrace = (
    chunkId: number,
    probability: number,
    triggered: boolean = probability > 0.5
  ): VADDebugTrace => ({
    type: 'vad_debug_trace',
    timestamp_start: chunkId * 0.5,
    timestamp_end: (chunkId + 1) * 0.5,
    rms_amplitude: 0.05,
    silero_probability: probability,
    threshold: 0.5,
    is_triggered: triggered,
    current_state: triggered ? 'speech' : 'silence',
    chunk_id: chunkId,
  });

  describe('VAD_COLORS', () => {
    it('defines colors for speech and silence', () => {
      expect(VAD_COLORS.speech).toBeDefined();
      expect(VAD_COLORS.silence).toBeDefined();
      expect(VAD_COLORS.threshold).toBeDefined();
      expect(VAD_COLORS.probability).toBeDefined();
    });
  });

  describe('Rendering', () => {
    it('renders without crashing', () => {
      render(<VADInspector traces={[]} />);
      expect(screen.getByText(/vad inspector/i)).toBeInTheDocument();
    });

    it('renders empty state when no traces', () => {
      render(<VADInspector traces={[]} />);
      expect(screen.getByText(/no vad data/i)).toBeInTheDocument();
    });

    it('renders waveform container', () => {
      const { container } = render(
        <VADInspector traces={[createVADTrace(1, 0.8)]} />
      );
      expect(container.querySelector('.vad-inspector__waveform')).toBeInTheDocument();
    });

    it('renders probability overlay', () => {
      const { container } = render(
        <VADInspector traces={[createVADTrace(1, 0.8)]} />
      );
      expect(container.querySelector('.vad-inspector__probability')).toBeInTheDocument();
    });
  });

  describe('Threshold Display', () => {
    it('displays current threshold value', () => {
      render(<VADInspector traces={[createVADTrace(1, 0.8)]} threshold={0.5} />);
      expect(screen.getByText(/0\.50|50%/)).toBeInTheDocument();
    });

    it('shows threshold line in probability chart', () => {
      const { container } = render(
        <VADInspector traces={[createVADTrace(1, 0.8)]} threshold={0.5} />
      );
      expect(container.querySelector('.vad-inspector__threshold-line')).toBeInTheDocument();
    });
  });

  describe('Threshold Adjustment', () => {
    it('calls onThresholdChange when threshold is adjusted', () => {
      const onThresholdChange = vi.fn();
      render(
        <VADInspector
          traces={[createVADTrace(1, 0.8)]}
          threshold={0.5}
          onThresholdChange={onThresholdChange}
        />
      );

      const slider = screen.getByRole('slider', { name: /threshold/i });
      fireEvent.change(slider, { target: { value: '0.7' } });
      expect(onThresholdChange).toHaveBeenCalledWith(0.7);
    });

    it('disables threshold adjustment when not editable', () => {
      render(
        <VADInspector
          traces={[createVADTrace(1, 0.8)]}
          threshold={0.5}
          allowThresholdEdit={false}
        />
      );

      const slider = screen.getByRole('slider', { name: /threshold/i });
      expect(slider).toBeDisabled();
    });
  });

  describe('Speech/Silence Regions', () => {
    it('shows speech regions when probability > threshold', () => {
      const traces = [
        createVADTrace(1, 0.8, true),
        createVADTrace(2, 0.9, true),
        createVADTrace(3, 0.3, false),
      ];
      const { container } = render(<VADInspector traces={traces} threshold={0.5} />);

      const regions = container.querySelectorAll('.vad-inspector__region');
      expect(regions.length).toBeGreaterThan(0);
    });

    it('applies speech styling to speech regions', () => {
      const traces = [createVADTrace(1, 0.8, true)];
      const { container } = render(<VADInspector traces={traces} />);

      expect(container.querySelector('.vad-inspector__region--speech')).toBeInTheDocument();
    });

    it('applies silence styling to silence regions', () => {
      const traces = [createVADTrace(1, 0.2, false)];
      const { container } = render(<VADInspector traces={traces} />);

      expect(container.querySelector('.vad-inspector__region--silence')).toBeInTheDocument();
    });
  });

  describe('Statistics', () => {
    it('displays current probability', () => {
      const traces = [createVADTrace(1, 0.75)];
      render(<VADInspector traces={traces} />);
      expect(screen.getByText(/0\.75|75%/)).toBeInTheDocument();
    });

    it('displays speech ratio', () => {
      const traces = [
        createVADTrace(1, 0.8, true),
        createVADTrace(2, 0.9, true),
        createVADTrace(3, 0.3, false),
        createVADTrace(4, 0.2, false),
      ];
      render(<VADInspector traces={traces} />);
      // 2 out of 4 chunks are speech = 50%
      expect(screen.getByText(/50%/)).toBeInTheDocument();
    });

    it('displays chunk count', () => {
      const traces = Array.from({ length: 10 }, (_, i) => createVADTrace(i, 0.5));
      render(<VADInspector traces={traces} />);
      expect(screen.getByText(/10/)).toBeInTheDocument();
    });
  });

  describe('Audio Loading', () => {
    it('accepts audioUrl prop', () => {
      // Just verify it renders without error with audioUrl
      const { container } = render(
        <VADInspector traces={[createVADTrace(1, 0.8)]} audioUrl="/test.wav" />
      );
      expect(container.firstChild).toBeInTheDocument();
    });

    it('accepts audioBlob prop', () => {
      const blob = new Blob(['test'], { type: 'audio/wav' });
      const { container } = render(
        <VADInspector traces={[createVADTrace(1, 0.8)]} audioBlob={blob} />
      );
      expect(container.firstChild).toBeInTheDocument();
    });
  });

  describe('Custom className', () => {
    it('applies custom className', () => {
      const { container } = render(
        <VADInspector traces={[]} className="my-custom-class" />
      );
      expect(container.firstChild).toHaveClass('my-custom-class');
    });
  });

  describe('Compact Mode', () => {
    it('renders in compact mode when specified', () => {
      const { container } = render(
        <VADInspector traces={[createVADTrace(1, 0.8)]} compact={true} />
      );
      expect(container.querySelector('.vad-inspector--compact')).toBeInTheDocument();
    });

    it('hides statistics in compact mode', () => {
      render(<VADInspector traces={[createVADTrace(1, 0.8)]} compact={true} />);
      expect(screen.queryByText(/speech ratio/i)).not.toBeInTheDocument();
    });
  });
});
