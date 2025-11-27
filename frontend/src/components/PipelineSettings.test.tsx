/**
 * Tests for PipelineSettings component
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import { PipelineSettings } from './PipelineSettings';
import { usePipelineConfigStore } from '../store/pipelineConfigStore';
import { PIPELINE_CONFIG_DEFAULTS } from '../types/pipelineConfig';

// Reset store before each test
beforeEach(() => {
  act(() => {
    usePipelineConfigStore.getState().resetToDefaults();
    usePipelineConfigStore.getState().setApplied(false);
    usePipelineConfigStore.getState().setLastAck(null);
    usePipelineConfigStore.getState().markChangesSaved();
  });
});

describe('PipelineSettings', () => {
  describe('rendering', () => {
    it('renders with header', () => {
      render(<PipelineSettings />);
      expect(screen.getByText('Pipeline Settings')).toBeInTheDocument();
    });

    it('renders all sections when expanded', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      expect(screen.getByText('Voice Detection')).toBeInTheDocument();
      expect(screen.getByText('Timing')).toBeInTheDocument();
      expect(screen.getByText('Interim Updates')).toBeInTheDocument();
      expect(screen.getByText('Advanced')).toBeInTheDocument();
    });

    it('renders action buttons', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      expect(screen.getByRole('button', { name: /show help/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /reset/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /apply/i })).toBeInTheDocument();
    });

    it('renders all sliders', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      expect(screen.getByLabelText(/vad threshold/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/min speech duration.*ms/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/interim update interval/i)).toBeInTheDocument();
    });
  });

  describe('expand/collapse', () => {
    it('can be collapsed', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      // Initially expanded - sections visible
      expect(screen.getByText('Voice Detection')).toBeInTheDocument();

      // Click header to collapse
      fireEvent.click(screen.getByText('Pipeline Settings'));

      // Sections should be hidden
      expect(screen.queryByText('Voice Detection')).not.toBeInTheDocument();
    });

    it('can be expanded', () => {
      render(<PipelineSettings defaultExpanded={false} />);

      // Initially collapsed - sections hidden
      expect(screen.queryByText('Voice Detection')).not.toBeInTheDocument();

      // Click header to expand
      fireEvent.click(screen.getByText('Pipeline Settings'));

      // Sections should be visible
      expect(screen.getByText('Voice Detection')).toBeInTheDocument();
    });

    it('supports keyboard navigation', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      const header = screen.getByText('Pipeline Settings').closest('[role="button"]');
      expect(header).toBeInTheDocument();

      // Press Enter to toggle
      fireEvent.keyDown(header!, { key: 'Enter' });

      // Should collapse
      expect(screen.queryByText('Voice Detection')).not.toBeInTheDocument();
    });
  });

  describe('slider interactions', () => {
    it('updates config when slider changes', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      const { config } = usePipelineConfigStore.getState();
      expect(config.vad_threshold).toBe(0.7);
    });

    it('shows current value next to slider', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      // Default VAD threshold is 0.5
      expect(screen.getByText('0.50')).toBeInTheDocument();

      // Change value
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.75' } });

      // New value should be displayed
      expect(screen.getByText('0.75')).toBeInTheDocument();
    });

    it('disables sliders when disabled prop is true', () => {
      render(<PipelineSettings defaultExpanded={true} disabled={true} />);

      const slider = screen.getByLabelText(/vad threshold/i);
      expect(slider).toBeDisabled();
    });
  });

  describe('actions', () => {
    it('calls onApply when Apply button clicked', () => {
      const onApply = vi.fn();
      render(<PipelineSettings defaultExpanded={true} onApply={onApply} isConnected={true} />);

      // Make a change first
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      // Click Apply
      fireEvent.click(screen.getByRole('button', { name: /apply/i }));

      expect(onApply).toHaveBeenCalledWith({ vad_threshold: 0.7 });
    });

    it('Apply button is disabled when no changes', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      const applyButton = screen.getByRole('button', { name: /apply/i });
      expect(applyButton).toBeDisabled();
    });

    it('Apply button is enabled when there are changes and connected', () => {
      render(<PipelineSettings defaultExpanded={true} isConnected={true} />);

      // Make a change
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      const applyButton = screen.getByRole('button', { name: /apply/i });
      expect(applyButton).not.toBeDisabled();
    });

    it('Apply button is disabled when not connected even with changes', () => {
      render(<PipelineSettings defaultExpanded={true} isConnected={false} />);

      // Make a change
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      const applyButton = screen.getByRole('button', { name: /apply/i });
      expect(applyButton).toBeDisabled();
    });

    it('Reset button resets all values to defaults', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      // Make some changes
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.9' } });

      // Click Reset
      fireEvent.click(screen.getByRole('button', { name: /reset/i }));

      // Check store is reset
      const { config } = usePipelineConfigStore.getState();
      expect(config.vad_threshold).toBe(PIPELINE_CONFIG_DEFAULTS.vad_threshold);
    });

    it('Show Help button toggles descriptions', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      // Initially no descriptions
      expect(screen.queryByText(/speech detection confidence/i)).not.toBeInTheDocument();

      // Click Show Help
      fireEvent.click(screen.getByRole('button', { name: /show help/i }));

      // Descriptions should appear
      expect(screen.getByText(/speech detection confidence/i)).toBeInTheDocument();

      // Button text should change
      expect(screen.getByRole('button', { name: /hide help/i })).toBeInTheDocument();
    });

    it('shows auto-apply notice when not connected with unsaved changes', () => {
      render(<PipelineSettings defaultExpanded={true} isConnected={false} />);

      // Make a change
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      // Notice should appear
      expect(screen.getByText(/settings will be applied automatically when recording starts/i)).toBeInTheDocument();
    });

    it('does not show auto-apply notice when connected', () => {
      render(<PipelineSettings defaultExpanded={true} isConnected={true} />);

      // Make a change
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      // Notice should NOT appear
      expect(screen.queryByText(/settings will be applied automatically when recording starts/i)).not.toBeInTheDocument();
    });
  });

  describe('status indicators', () => {
    it('shows Applied status when config is applied', () => {
      act(() => {
        usePipelineConfigStore.getState().setApplied(true);
      });

      render(<PipelineSettings defaultExpanded={true} />);
      expect(screen.getByText('Applied')).toBeInTheDocument();
    });

    it('shows Pending status when there are unsaved changes', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      // Make a change
      const slider = screen.getByLabelText(/vad threshold/i);
      fireEvent.change(slider, { target: { value: '0.7' } });

      expect(screen.getByText('Pending')).toBeInTheDocument();
    });

    it('shows error message when ack indicates failure', () => {
      act(() => {
        usePipelineConfigStore.getState().setLastAck({
          type: 'configuration_ack',
          success: false,
          message: 'Configuration failed: invalid value',
          config: {},
        });
      });

      render(<PipelineSettings defaultExpanded={true} />);
      expect(screen.getByRole('alert')).toHaveTextContent('Configuration failed: invalid value');
    });
  });

  describe('accessibility', () => {
    it('has accessible slider labels', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      const slider = screen.getByLabelText(/vad threshold/i);
      expect(slider).toHaveAttribute('aria-label');
    });

    it('header has aria-expanded attribute', () => {
      render(<PipelineSettings defaultExpanded={true} />);

      const header = screen.getByText('Pipeline Settings').closest('[role="button"]');
      expect(header).toHaveAttribute('aria-expanded', 'true');
    });
  });
});
