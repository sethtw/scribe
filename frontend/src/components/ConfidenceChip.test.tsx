import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { ConfidenceChip, getConfidenceLevel, getConfidenceColor } from './ConfidenceChip';

describe('ConfidenceChip', () => {
  describe('getConfidenceLevel', () => {
    it('returns "high" for avg_logprob > -0.5', () => {
      expect(getConfidenceLevel(-0.3)).toBe('high');
      expect(getConfidenceLevel(-0.1)).toBe('high');
      expect(getConfidenceLevel(0)).toBe('high');
    });

    it('returns "medium" for avg_logprob between -1.0 and -0.5', () => {
      expect(getConfidenceLevel(-0.7)).toBe('medium');
      expect(getConfidenceLevel(-0.9)).toBe('medium');
    });

    it('returns "low" for avg_logprob < -1.0', () => {
      expect(getConfidenceLevel(-1.5)).toBe('low');
      expect(getConfidenceLevel(-2.0)).toBe('low');
    });

    it('returns "unknown" for null/undefined', () => {
      expect(getConfidenceLevel(null)).toBe('unknown');
      expect(getConfidenceLevel(undefined)).toBe('unknown');
    });
  });

  describe('getConfidenceColor', () => {
    it('returns green for high confidence', () => {
      expect(getConfidenceColor('high')).toBe('#22c55e');
    });

    it('returns yellow for medium confidence', () => {
      expect(getConfidenceColor('medium')).toBe('#eab308');
    });

    it('returns red for low confidence', () => {
      expect(getConfidenceColor('low')).toBe('#ef4444');
    });

    it('returns gray for unknown', () => {
      expect(getConfidenceColor('unknown')).toBe('#9ca3af');
    });
  });

  describe('Rendering', () => {
    it('renders text content', () => {
      render(
        <ConfidenceChip
          text="Hello world"
          avgLogprob={-0.3}
        />
      );
      expect(screen.getByText('Hello world')).toBeInTheDocument();
    });

    it('applies high confidence styling', () => {
      const { container } = render(
        <ConfidenceChip
          text="High confidence"
          avgLogprob={-0.3}
        />
      );
      expect(container.firstChild).toHaveClass('confidence-chip--high');
    });

    it('applies medium confidence styling', () => {
      const { container } = render(
        <ConfidenceChip
          text="Medium confidence"
          avgLogprob={-0.7}
        />
      );
      expect(container.firstChild).toHaveClass('confidence-chip--medium');
    });

    it('applies low confidence styling', () => {
      const { container } = render(
        <ConfidenceChip
          text="Low confidence"
          avgLogprob={-1.5}
        />
      );
      expect(container.firstChild).toHaveClass('confidence-chip--low');
    });

    it('applies unknown styling when no avgLogprob provided', () => {
      const { container } = render(
        <ConfidenceChip text="Unknown" />
      );
      expect(container.firstChild).toHaveClass('confidence-chip--unknown');
    });
  });

  describe('Hallucination indicator', () => {
    it('shows hallucination warning when isLikelyHallucination is true', () => {
      render(
        <ConfidenceChip
          text="Suspicious text"
          avgLogprob={-1.5}
          isLikelyHallucination={true}
        />
      );
      expect(screen.getByTitle(/likely hallucination/i)).toBeInTheDocument();
    });

    it('does not show hallucination warning when isLikelyHallucination is false', () => {
      render(
        <ConfidenceChip
          text="Normal text"
          avgLogprob={-0.3}
          isLikelyHallucination={false}
        />
      );
      expect(screen.queryByTitle(/likely hallucination/i)).not.toBeInTheDocument();
    });

    it('applies hallucination class when flagged', () => {
      const { container } = render(
        <ConfidenceChip
          text="Hallucination"
          avgLogprob={-2.0}
          isLikelyHallucination={true}
        />
      );
      expect(container.firstChild).toHaveClass('confidence-chip--hallucination');
    });
  });

  describe('No speech probability indicator', () => {
    it('shows no-speech indicator when noSpeechProb > 0.5', () => {
      render(
        <ConfidenceChip
          text="Maybe noise"
          avgLogprob={-0.5}
          noSpeechProb={0.7}
        />
      );
      expect(screen.getByTitle(/high no-speech probability/i)).toBeInTheDocument();
    });

    it('does not show no-speech indicator when noSpeechProb <= 0.5', () => {
      render(
        <ConfidenceChip
          text="Normal speech"
          avgLogprob={-0.3}
          noSpeechProb={0.2}
        />
      );
      expect(screen.queryByTitle(/no-speech/i)).not.toBeInTheDocument();
    });
  });

  describe('Tooltip/Details', () => {
    it('shows tooltip with metrics on hover', () => {
      render(
        <ConfidenceChip
          text="Details test"
          avgLogprob={-0.5}
          noSpeechProb={0.1}
          compressionRatio={1.5}
          showTooltip={true}
        />
      );
      const chip = screen.getByText('Details test');
      fireEvent.mouseEnter(chip);
      expect(screen.getByText(/avg_logprob/i)).toBeInTheDocument();
    });

    it('hides tooltip when showTooltip is false', () => {
      render(
        <ConfidenceChip
          text="No tooltip"
          avgLogprob={-0.5}
          showTooltip={false}
        />
      );
      const chip = screen.getByText('No tooltip');
      fireEvent.mouseEnter(chip);
      expect(screen.queryByText(/avg_logprob/i)).not.toBeInTheDocument();
    });
  });

  describe('Click handler', () => {
    it('calls onClick when clicked', () => {
      const handleClick = vi.fn();
      render(
        <ConfidenceChip
          text="Clickable"
          avgLogprob={-0.3}
          onClick={handleClick}
        />
      );
      fireEvent.click(screen.getByText('Clickable'));
      expect(handleClick).toHaveBeenCalled();
    });
  });

  describe('Custom className', () => {
    it('applies custom className', () => {
      const { container } = render(
        <ConfidenceChip
          text="Custom"
          avgLogprob={-0.3}
          className="my-custom-class"
        />
      );
      expect(container.firstChild).toHaveClass('my-custom-class');
    });
  });
});
