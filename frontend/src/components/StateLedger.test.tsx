import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import {
  StateLedger,
  StateTransition,
  TransitionType,
  TRANSITION_COLORS,
  formatTimestamp,
} from './StateLedger';

describe('StateLedger', () => {
  const createTransition = (
    id: number,
    type: TransitionType,
    overrides: Partial<StateTransition> = {}
  ): StateTransition => ({
    id: `trans-${id}`,
    timestamp: Date.now() - (100 - id) * 1000,
    type,
    segment_id: `seg-${id}`,
    start_time: id * 0.5,
    end_time: (id + 1) * 0.5,
    text: `Transition ${id} text`,
    is_collision: false,
    ...overrides,
  });

  describe('TRANSITION_COLORS', () => {
    it('defines colors for all transition types', () => {
      expect(TRANSITION_COLORS.partial).toBeDefined();
      expect(TRANSITION_COLORS.final).toBeDefined();
      expect(TRANSITION_COLORS.merge).toBeDefined();
      expect(TRANSITION_COLORS.replace).toBeDefined();
      expect(TRANSITION_COLORS.collision).toBeDefined();
    });
  });

  describe('formatTimestamp', () => {
    it('formats timestamp as HH:MM:SS.mmm', () => {
      // Create a specific timestamp
      const date = new Date(2025, 0, 1, 14, 30, 45, 123);
      const result = formatTimestamp(date.getTime());
      expect(result).toMatch(/\d{2}:\d{2}:\d{2}\.\d{3}/);
    });
  });

  describe('Rendering', () => {
    it('renders empty state when no transitions', () => {
      render(<StateLedger transitions={[]} />);
      expect(screen.getByText(/no transitions/i)).toBeInTheDocument();
    });

    it('renders header', () => {
      render(<StateLedger transitions={[createTransition(1, 'partial')]} />);
      expect(screen.getByText(/state ledger/i)).toBeInTheDocument();
    });

    it('renders transition entries', () => {
      const transitions = [
        createTransition(1, 'partial'),
        createTransition(2, 'final'),
      ];
      render(<StateLedger transitions={transitions} />);
      expect(screen.getByText(/transition 1 text/i)).toBeInTheDocument();
      expect(screen.getByText(/transition 2 text/i)).toBeInTheDocument();
    });

    it('shows transition type labels', () => {
      const transitions = [
        createTransition(1, 'partial'),
        createTransition(2, 'final'),
        createTransition(3, 'merge'),
      ];
      render(<StateLedger transitions={transitions} />);
      expect(screen.getByText(/partial/i)).toBeInTheDocument();
      expect(screen.getByText(/final/i)).toBeInTheDocument();
      expect(screen.getByText(/merge/i)).toBeInTheDocument();
    });
  });

  describe('Collision Highlighting', () => {
    it('does not highlight non-collision entries', () => {
      const { container } = render(
        <StateLedger
          transitions={[createTransition(1, 'partial', { is_collision: false })]}
        />
      );
      expect(
        container.querySelector('.state-ledger__entry--collision')
      ).toBeNull();
    });

    it('highlights collision entries', () => {
      const { container } = render(
        <StateLedger
          transitions={[createTransition(1, 'partial', { is_collision: true })]}
        />
      );
      expect(
        container.querySelector('.state-ledger__entry--collision')
      ).toBeInTheDocument();
    });

    it('shows collision warning icon', () => {
      render(
        <StateLedger
          transitions={[createTransition(1, 'partial', { is_collision: true })]}
        />
      );
      expect(screen.getByTitle(/collision/i)).toBeInTheDocument();
    });
  });

  describe('Timestamp Display', () => {
    it('shows timestamps for each entry', () => {
      const transitions = [createTransition(1, 'partial')];
      render(<StateLedger transitions={transitions} />);
      // Should show time format
      expect(screen.getByText(/\d{2}:\d{2}:\d{2}/)).toBeInTheDocument();
    });

    it('shows segment time range', () => {
      const transitions = [
        createTransition(1, 'final', { start_time: 1.5, end_time: 3.0 }),
      ];
      render(<StateLedger transitions={transitions} />);
      // Should show segment timing like "1.50s - 3.00s"
      expect(screen.getByText(/1\.50.*3\.00/)).toBeInTheDocument();
    });
  });

  describe('Type-based Styling', () => {
    it('applies partial styling', () => {
      const { container } = render(
        <StateLedger transitions={[createTransition(1, 'partial')]} />
      );
      expect(
        container.querySelector('.state-ledger__type--partial')
      ).toBeInTheDocument();
    });

    it('applies final styling', () => {
      const { container } = render(
        <StateLedger transitions={[createTransition(1, 'final')]} />
      );
      expect(
        container.querySelector('.state-ledger__type--final')
      ).toBeInTheDocument();
    });

    it('applies merge styling', () => {
      const { container } = render(
        <StateLedger transitions={[createTransition(1, 'merge')]} />
      );
      expect(
        container.querySelector('.state-ledger__type--merge')
      ).toBeInTheDocument();
    });

    it('applies replace styling', () => {
      const { container } = render(
        <StateLedger transitions={[createTransition(1, 'replace')]} />
      );
      expect(
        container.querySelector('.state-ledger__type--replace')
      ).toBeInTheDocument();
    });
  });

  describe('Max Entries', () => {
    it('limits displayed entries to maxEntries', () => {
      const transitions = Array.from({ length: 100 }, (_, i) =>
        createTransition(i + 1, 'partial')
      );
      render(<StateLedger transitions={transitions} maxEntries={20} />);

      // Should show most recent 20 entries
      expect(screen.queryByText(/transition 1 text/i)).not.toBeInTheDocument();
      expect(screen.getByText(/transition 100 text/i)).toBeInTheDocument();
    });

    it('uses default maxEntries of 50', () => {
      const transitions = Array.from({ length: 60 }, (_, i) =>
        createTransition(i + 1, 'partial')
      );
      render(<StateLedger transitions={transitions} />);

      // Should show most recent 50 entries (11-60)
      expect(screen.queryByText(/transition 10 text/i)).not.toBeInTheDocument();
      expect(screen.getByText(/transition 60 text/i)).toBeInTheDocument();
    });
  });

  describe('Ordering', () => {
    it('displays entries in reverse chronological order (newest first)', () => {
      const transitions = [
        createTransition(1, 'partial'),
        createTransition(2, 'final'),
        createTransition(3, 'merge'),
      ];
      const { container } = render(<StateLedger transitions={transitions} />);

      const entries = container.querySelectorAll('.state-ledger__entry');
      // First entry should be the newest (transition 3)
      expect(entries[0].textContent).toContain('Transition 3');
      expect(entries[2].textContent).toContain('Transition 1');
    });
  });

  describe('Custom className', () => {
    it('applies custom className', () => {
      const { container } = render(
        <StateLedger
          transitions={[createTransition(1, 'partial')]}
          className="my-custom-class"
        />
      );
      expect(container.firstChild).toHaveClass('my-custom-class');
    });
  });

  describe('Auto-scroll', () => {
    it('accepts autoScroll prop', () => {
      // Just verify it renders without error
      const { container } = render(
        <StateLedger
          transitions={[createTransition(1, 'partial')]}
          autoScroll={true}
        />
      );
      expect(container.firstChild).toBeInTheDocument();
    });
  });
});
