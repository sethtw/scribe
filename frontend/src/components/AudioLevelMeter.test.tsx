/**
 * Tests for AudioLevelMeter component
 * TDD: These tests are written BEFORE implementation
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { AudioLevelMeter } from './AudioLevelMeter';

describe('AudioLevelMeter', () => {
  describe('rendering', () => {
    it('should render meter with label', () => {
      render(<AudioLevelMeter label="Microphone" level={0.5} />);

      expect(screen.getByText('Microphone')).toBeInTheDocument();
    });

    it('should render meter bar', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.5} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter).toBeInTheDocument();
    });

    it('should display level percentage', () => {
      render(<AudioLevelMeter label="Microphone" level={0.5} />);

      expect(screen.getByText('50%')).toBeInTheDocument();
    });
  });

  describe('level visualization', () => {
    it('should show 0% for level 0', () => {
      render(<AudioLevelMeter label="Microphone" level={0} />);

      expect(screen.getByText('0%')).toBeInTheDocument();
    });

    it('should show 100% for level 1', () => {
      render(<AudioLevelMeter label="Microphone" level={1} />);

      expect(screen.getByText('100%')).toBeInTheDocument();
    });

    it('should show 75% for level 0.75', () => {
      render(<AudioLevelMeter label="Microphone" level={0.75} />);

      expect(screen.getByText('75%')).toBeInTheDocument();
    });

    it('should clamp level above 1 to 100%', () => {
      render(<AudioLevelMeter label="Microphone" level={1.5} />);

      expect(screen.getByText('100%')).toBeInTheDocument();
    });

    it('should clamp level below 0 to 0%', () => {
      render(<AudioLevelMeter label="Microphone" level={-0.5} />);

      expect(screen.getByText('0%')).toBeInTheDocument();
    });
  });

  describe('visual states', () => {
    it('should apply warning style when level > 0.8', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.85} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter?.className).toMatch(/warning|yellow|caution/i);
    });

    it('should apply danger style when level > 0.95 (clipping)', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.98} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter?.className).toMatch(/danger|red|clip/i);
    });

    it('should apply normal style when level < 0.8', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.5} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter?.className).toMatch(/normal|green|ok/i);
    });
  });

  describe('accessibility', () => {
    it('should have aria-label with level information', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.5} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter).toHaveAttribute('aria-label');
      expect(meter?.getAttribute('aria-label')).toContain('Microphone');
      expect(meter?.getAttribute('aria-label')).toContain('50');
    });

    it('should have aria-valuenow set to percentage', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.75} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter).toHaveAttribute('aria-valuenow', '75');
    });

    it('should have aria-valuemin and aria-valuemax', () => {
      const { container } = render(
        <AudioLevelMeter label="Microphone" level={0.5} />
      );

      const meter = container.querySelector('[role="meter"]');
      expect(meter).toHaveAttribute('aria-valuemin', '0');
      expect(meter).toHaveAttribute('aria-valuemax', '100');
    });
  });

  describe('optional features', () => {
    it('should support custom className', () => {
      const { container } = render(
        <AudioLevelMeter
          label="Microphone"
          level={0.5}
          className="custom-class"
        />
      );

      expect(container.firstChild).toHaveClass('custom-class');
    });

    it('should show label when showLabel is true (default)', () => {
      render(<AudioLevelMeter label="Microphone" level={0.5} />);

      expect(screen.getByText('Microphone')).toBeInTheDocument();
    });

    it('should hide label when showLabel is false', () => {
      render(
        <AudioLevelMeter label="Microphone" level={0.5} showLabel={false} />
      );

      expect(screen.queryByText('Microphone')).not.toBeInTheDocument();
    });
  });
});
