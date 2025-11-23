/**
 * Tests for GainControls component
 * TDD: These tests are written BEFORE implementation
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { GainControls } from './GainControls';
import type { GainSettings } from '../types/audio';

describe('GainControls', () => {
  const defaultGainSettings: GainSettings = {
    microphone: 0,
    system: -15,
  };

  describe('rendering', () => {
    it('should render microphone gain slider', () => {
      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={vi.fn()} />
      );

      expect(screen.getByLabelText(/microphone/i)).toBeInTheDocument();
    });

    it('should render system audio gain slider', () => {
      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={vi.fn()} />
      );

      expect(screen.getByLabelText(/system/i)).toBeInTheDocument();
    });

    it('should display current gain values', () => {
      render(
        <GainControls
          gainSettings={{ microphone: 5, system: -10 }}
          onGainChange={vi.fn()}
        />
      );

      expect(screen.getByText('+5 dB')).toBeInTheDocument();
      expect(screen.getByText('-10 dB')).toBeInTheDocument();
    });

    it('should display 0 dB without sign', () => {
      render(
        <GainControls
          gainSettings={{ microphone: 0, system: 0 }}
          onGainChange={vi.fn()}
        />
      );

      const zeroLabels = screen.getAllByText('0 dB');
      expect(zeroLabels).toHaveLength(2);
    });
  });

  describe('microphone gain control', () => {
    it('should have correct min/max range (-20 to +20)', () => {
      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={vi.fn()} />
      );

      const micSlider = screen.getByLabelText(/microphone/i);
      expect(micSlider).toHaveAttribute('min', '-20');
      expect(micSlider).toHaveAttribute('max', '20');
    });

    it('should reflect current microphone gain value', () => {
      render(
        <GainControls
          gainSettings={{ microphone: 10, system: -15 }}
          onGainChange={vi.fn()}
        />
      );

      const micSlider = screen.getByLabelText(/microphone/i);
      expect(micSlider).toHaveValue('10');
    });

    it('should call onGainChange when microphone slider moves', () => {
      const onGainChange = vi.fn();

      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={onGainChange} />
      );

      const micSlider = screen.getByLabelText(/microphone/i);
      fireEvent.change(micSlider, { target: { value: '5' } });

      expect(onGainChange).toHaveBeenCalledWith({
        microphone: 5,
        system: -15,
      });
    });
  });

  describe('system audio gain control', () => {
    it('should have correct min/max range (-30 to 0)', () => {
      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={vi.fn()} />
      );

      const systemSlider = screen.getByLabelText(/system/i);
      expect(systemSlider).toHaveAttribute('min', '-30');
      expect(systemSlider).toHaveAttribute('max', '0');
    });

    it('should reflect current system gain value', () => {
      render(
        <GainControls
          gainSettings={{ microphone: 0, system: -20 }}
          onGainChange={vi.fn()}
        />
      );

      const systemSlider = screen.getByLabelText(/system/i);
      expect(systemSlider).toHaveValue('-20');
    });

    it('should call onGainChange when system slider moves', () => {
      const onGainChange = vi.fn();

      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={onGainChange} />
      );

      const systemSlider = screen.getByLabelText(/system/i);
      fireEvent.change(systemSlider, { target: { value: '-10' } });

      expect(onGainChange).toHaveBeenCalledWith({
        microphone: 0,
        system: -10,
      });
    });
  });

  describe('reset functionality', () => {
    it('should render reset button', () => {
      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={vi.fn()} />
      );

      expect(screen.getByRole('button', { name: /reset/i })).toBeInTheDocument();
    });

    it('should call onGainChange with defaults when reset clicked', async () => {
      const user = userEvent.setup();
      const onGainChange = vi.fn();

      render(
        <GainControls
          gainSettings={{ microphone: 10, system: -5 }}
          onGainChange={onGainChange}
        />
      );

      const resetButton = screen.getByRole('button', { name: /reset/i });
      await user.click(resetButton);

      expect(onGainChange).toHaveBeenCalledWith({
        microphone: 0,
        system: -15,
      });
    });
  });

  describe('accessibility', () => {
    it('should have proper labels for sliders', () => {
      render(
        <GainControls gainSettings={defaultGainSettings} onGainChange={vi.fn()} />
      );

      expect(screen.getByLabelText(/microphone gain/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/system audio gain/i)).toBeInTheDocument();
    });

    it('should have aria-valuetext with dB value', () => {
      render(
        <GainControls
          gainSettings={{ microphone: 5, system: -10 }}
          onGainChange={vi.fn()}
        />
      );

      const micSlider = screen.getByLabelText(/microphone/i);
      const systemSlider = screen.getByLabelText(/system/i);

      expect(micSlider).toHaveAttribute('aria-valuetext', '+5 dB');
      expect(systemSlider).toHaveAttribute('aria-valuetext', '-10 dB');
    });
  });

  describe('optional features', () => {
    it('should support custom className', () => {
      const { container } = render(
        <GainControls
          gainSettings={defaultGainSettings}
          onGainChange={vi.fn()}
          className="custom-class"
        />
      );

      expect(container.firstChild).toHaveClass('custom-class');
    });

    it('should support disabled state', () => {
      render(
        <GainControls
          gainSettings={defaultGainSettings}
          onGainChange={vi.fn()}
          disabled
        />
      );

      const micSlider = screen.getByLabelText(/microphone/i);
      const systemSlider = screen.getByLabelText(/system/i);

      expect(micSlider).toBeDisabled();
      expect(systemSlider).toBeDisabled();
    });
  });
});
