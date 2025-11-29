import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { TelemetryPanel } from './TelemetryPanel';
import { useTelemetryStore } from '../store/telemetryStore';
import { createEmptySummary, type TelemetrySummary } from '../types/telemetry';

// Mock the store
vi.mock('../store/telemetryStore', () => ({
  useTelemetryStore: vi.fn(),
}));

const mockTelemetryStore = useTelemetryStore as unknown as ReturnType<typeof vi.fn>;

describe('TelemetryPanel', () => {
  const defaultMockState = {
    summary: createEmptySummary(),
    history: [],
    lastUpdate: 0,
    isEnabled: true,
    setEnabled: vi.fn(),
    updateFromServer: vi.fn(),
    reset: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockTelemetryStore.mockReturnValue(defaultMockState);
  });

  describe('Header', () => {
    it('renders Performance title', () => {
      render(<TelemetryPanel />);
      expect(screen.getByText('Performance')).toBeInTheDocument();
    });

    it('displays RTF value', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), real_time_factor: 0.45 },
      });
      render(<TelemetryPanel />);
      expect(screen.getByText('0.45x RTF')).toBeInTheDocument();
    });

    it('shows green health indicator for low RTF', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), real_time_factor: 0.3 },
      });
      const { container } = render(<TelemetryPanel />);
      expect(container.querySelector('.telemetry-panel__health-dot--green')).toBeInTheDocument();
    });

    it('shows yellow health indicator for medium RTF', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), real_time_factor: 0.85 },
      });
      const { container } = render(<TelemetryPanel />);
      expect(container.querySelector('.telemetry-panel__health-dot--yellow')).toBeInTheDocument();
    });

    it('shows red health indicator for high RTF', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), real_time_factor: 1.5 },
      });
      const { container } = render(<TelemetryPanel />);
      expect(container.querySelector('.telemetry-panel__health-dot--red')).toBeInTheDocument();
    });
  });

  describe('Expand/Collapse', () => {
    it('starts collapsed by default', () => {
      render(<TelemetryPanel />);
      expect(screen.queryByText('Stage Breakdown')).not.toBeInTheDocument();
    });

    it('starts expanded when defaultExpanded is true', () => {
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('Stage Breakdown')).toBeInTheDocument();
    });

    it('expands when header is clicked', () => {
      render(<TelemetryPanel />);
      fireEvent.click(screen.getByText('Performance'));
      expect(screen.getByText('Stage Breakdown')).toBeInTheDocument();
    });

    it('collapses when header is clicked while expanded', () => {
      render(<TelemetryPanel defaultExpanded={true} />);
      fireEvent.click(screen.getByText('Performance'));
      expect(screen.queryByText('Stage Breakdown')).not.toBeInTheDocument();
    });
  });

  describe('Metrics Display', () => {
    it('displays chunk count', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), chunks_processed: 42 },
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('42 chunks')).toBeInTheDocument();
    });

    it('displays error count when > 0', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), error_count: 3 },
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('3 errors')).toBeInTheDocument();
    });

    it('hides error count when 0', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), error_count: 0 },
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.queryByText(/errors/)).not.toBeInTheDocument();
    });

    it('displays health label', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: { ...createEmptySummary(), real_time_factor: 0.3 },
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('Excellent')).toBeInTheDocument();
    });

    it('displays Idle when RTF is 0', () => {
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('Idle')).toBeInTheDocument();
    });
  });

  describe('Stage Breakdown', () => {
    it('displays stage labels', () => {
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('VAD')).toBeInTheDocument();
      expect(screen.getByText('ASR')).toBeInTheDocument();
      expect(screen.getByText('Diarization')).toBeInTheDocument();
      expect(screen.getByText('Alignment')).toBeInTheDocument();
    });

    it('displays stage timing values', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        summary: {
          ...createEmptySummary(),
          vad_avg_ms: 10,
          asr_avg_ms: 100,
          diarization_avg_ms: 20,
          alignment_avg_ms: 5,
        },
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('10ms')).toBeInTheDocument();
      expect(screen.getByText('100ms')).toBeInTheDocument();
      expect(screen.getByText('20ms')).toBeInTheDocument();
      expect(screen.getByText('5ms')).toBeInTheDocument();
    });
  });

  describe('Footer', () => {
    it('displays last update time', () => {
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        lastUpdate: Date.now() / 1000,
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText(/Last update:/)).toBeInTheDocument();
    });

    it('displays "Never" when no updates received', () => {
      render(<TelemetryPanel defaultExpanded={true} />);
      expect(screen.getByText('Last update: Never')).toBeInTheDocument();
    });

    it('calls setEnabled when toggle is clicked', () => {
      const setEnabledMock = vi.fn();
      mockTelemetryStore.mockReturnValue({
        ...defaultMockState,
        setEnabled: setEnabledMock,
      });
      render(<TelemetryPanel defaultExpanded={true} />);
      fireEvent.click(screen.getByText('Disable'));
      expect(setEnabledMock).toHaveBeenCalledWith(false);
    });
  });

  describe('Custom className', () => {
    it('applies custom className', () => {
      const { container } = render(<TelemetryPanel className="custom-class" />);
      expect(container.firstChild).toHaveClass('custom-class');
    });
  });
});
