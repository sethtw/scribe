import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { DebugPanel } from './DebugPanel';
import { useDebugStore } from '../store/debugStore';

// Mock the debug store
vi.mock('../store/debugStore', () => ({
  useDebugStore: vi.fn(),
}));

const mockUseDebugStore = vi.mocked(useDebugStore);

describe('DebugPanel', () => {
  const defaultMockState = {
    debugMode: {
      enabled: false,
      options: {
        vad_traces: false,
        asr_confidence: false,
        telemetry: false,
      },
    },
    vadTraces: [],
    asrTraces: [],
    latestVADTrace: null,
    hallucinationCount: 0,
    averageLogprob: null,
    setDebugMode: vi.fn(),
    setDebugOptions: vi.fn(),
    updateDebugOptions: vi.fn(),
    addVADTrace: vi.fn(),
    clearVADTraces: vi.fn(),
    addASRTrace: vi.fn(),
    clearASRTraces: vi.fn(),
    exportToJSON: vi.fn(() => '{}'),
    reset: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockUseDebugStore.mockReturnValue(defaultMockState);
  });

  describe('Rendering', () => {
    it('renders debug panel header', () => {
      render(<DebugPanel />);
      expect(screen.getByText(/debug/i)).toBeInTheDocument();
    });

    it('renders collapsed by default', () => {
      render(<DebugPanel />);
      expect(screen.queryByText(/vad traces/i)).not.toBeInTheDocument();
    });

    it('can be expanded', () => {
      render(<DebugPanel />);
      const expandButton = screen.getByRole('button', { name: /expand|toggle/i });
      fireEvent.click(expandButton);
      expect(screen.getByText(/debug mode/i)).toBeInTheDocument();
    });

    it('respects defaultExpanded prop', () => {
      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByText(/debug mode/i)).toBeInTheDocument();
    });
  });

  describe('Debug Mode Toggle', () => {
    it('shows debug mode toggle', () => {
      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByRole('checkbox', { name: /debug mode|enable/i })).toBeInTheDocument();
    });

    it('calls setDebugMode when toggled', () => {
      const setDebugMode = vi.fn();
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        setDebugMode,
      });

      render(<DebugPanel defaultExpanded={true} />);
      const toggle = screen.getByRole('checkbox', { name: /debug mode|enable/i });
      fireEvent.click(toggle);
      expect(setDebugMode).toHaveBeenCalledWith(true);
    });

    it('shows enabled state', () => {
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        debugMode: { ...defaultMockState.debugMode, enabled: true },
      });

      render(<DebugPanel defaultExpanded={true} />);
      const toggle = screen.getByRole('checkbox', { name: /debug mode|enable/i });
      expect(toggle).toBeChecked();
    });
  });

  describe('Debug Options', () => {
    it('shows option checkboxes when expanded', () => {
      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByRole('checkbox', { name: /vad/i })).toBeInTheDocument();
      expect(screen.getByRole('checkbox', { name: /asr|confidence/i })).toBeInTheDocument();
      expect(screen.getByRole('checkbox', { name: /telemetry/i })).toBeInTheDocument();
    });

    it('calls updateDebugOptions when option toggled', () => {
      const updateDebugOptions = vi.fn();
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        updateDebugOptions,
      });

      render(<DebugPanel defaultExpanded={true} />);
      const vadCheckbox = screen.getByRole('checkbox', { name: /vad/i });
      fireEvent.click(vadCheckbox);
      expect(updateDebugOptions).toHaveBeenCalledWith({ vad_traces: true });
    });
  });

  describe('Statistics Display', () => {
    it('shows VAD trace count', () => {
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        vadTraces: [
          { type: 'vad_debug_trace', chunk_id: 1 },
          { type: 'vad_debug_trace', chunk_id: 2 },
        ] as any,
      });

      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByText(/2/)).toBeInTheDocument();
    });

    it('shows ASR trace count', () => {
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        asrTraces: [
          { type: 'asr_confidence_trace', segment_id: '1' },
        ] as any,
      });

      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByText(/1/)).toBeInTheDocument();
    });

    it('shows hallucination count', () => {
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        hallucinationCount: 3,
      });

      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByText(/3/)).toBeInTheDocument();
    });

    it('shows average logprob', () => {
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        averageLogprob: -0.5,
      });

      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByText(/-0\.5/)).toBeInTheDocument();
    });

    it('shows latest VAD probability', () => {
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        latestVADTrace: {
          type: 'vad_debug_trace',
          silero_probability: 0.85,
          is_triggered: true,
          current_state: 'speech',
          chunk_id: 5,
        } as any,
      });

      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByText(/0\.85|85%/)).toBeInTheDocument();
    });
  });

  describe('Export', () => {
    it('shows export button', () => {
      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByRole('button', { name: /export/i })).toBeInTheDocument();
    });

    it('calls exportToJSON when clicked', () => {
      const exportToJSON = vi.fn(() => '{"test": true}');
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        exportToJSON,
      });

      render(<DebugPanel defaultExpanded={true} />);
      fireEvent.click(screen.getByRole('button', { name: /export/i }));
      expect(exportToJSON).toHaveBeenCalled();
    });
  });

  describe('Clear Data', () => {
    it('shows clear button', () => {
      render(<DebugPanel defaultExpanded={true} />);
      expect(screen.getByRole('button', { name: /clear/i })).toBeInTheDocument();
    });

    it('clears traces when clicked', () => {
      const clearVADTraces = vi.fn();
      const clearASRTraces = vi.fn();
      mockUseDebugStore.mockReturnValue({
        ...defaultMockState,
        clearVADTraces,
        clearASRTraces,
      });

      render(<DebugPanel defaultExpanded={true} />);
      fireEvent.click(screen.getByRole('button', { name: /clear/i }));
      expect(clearVADTraces).toHaveBeenCalled();
      expect(clearASRTraces).toHaveBeenCalled();
    });
  });

  describe('Custom className', () => {
    it('applies custom className', () => {
      const { container } = render(<DebugPanel className="my-custom-class" />);
      expect(container.firstChild).toHaveClass('my-custom-class');
    });
  });
});
