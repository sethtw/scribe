/**
 * TranscriptViewer Component Tests
 *
 * Tests for the "Story Stream" design with Speaker Rail
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import { TranscriptViewer } from './TranscriptViewer';
import { useTranscriptStore } from '../store/transcriptStore';

describe('TranscriptViewer', () => {
  beforeEach(() => {
    // Reset store before each test
    useTranscriptStore.setState({
      confirmedSegments: [],
      interimSegment: null,
      speakerMap: {},
      isConnected: false,
    });
  });

  describe('Empty State', () => {
    it('should render the component', () => {
      render(<TranscriptViewer />);
      expect(screen.getByTestId('transcript-viewer')).toBeInTheDocument();
    });

    it('should display placeholder message when no segments', () => {
      render(<TranscriptViewer />);
      expect(
        screen.getByText(/transcript will appear here/i)
      ).toBeInTheDocument();
    });

    it('should show informative message about recording', () => {
      render(<TranscriptViewer />);
      expect(screen.getByText(/start recording/i)).toBeInTheDocument();
    });

    it('should have correct container styling class', () => {
      render(<TranscriptViewer />);
      const container = screen.getByTestId('transcript-viewer');
      expect(container).toHaveClass('transcript-viewer');
    });

    it('should not show footer when no segments', () => {
      render(<TranscriptViewer />);
      expect(screen.queryByTestId('transcript-footer')).not.toBeInTheDocument();
    });
  });

  describe('Layout', () => {
    it('should have a heading', () => {
      render(<TranscriptViewer />);
      const heading = screen.getByRole('heading', { level: 2 });
      expect(heading).toBeInTheDocument();
      expect(heading).toHaveTextContent('Transcript');
    });

    it('should have placeholder content section when empty', () => {
      render(<TranscriptViewer />);
      const placeholder = screen.getByTestId('transcript-placeholder');
      expect(placeholder).toBeInTheDocument();
    });

    it('should have transcript content container', () => {
      render(<TranscriptViewer />);
      expect(screen.getByTestId('transcript-content')).toBeInTheDocument();
    });

    it('should display connection status', () => {
      render(<TranscriptViewer />);
      expect(screen.getByTestId('connection-status')).toBeInTheDocument();
    });
  });

  describe('Segment Display', () => {
    it('should display transcript segments', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'The rogue rolls for stealth',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('The rogue rolls for stealth')).toBeInTheDocument();
    });

    it('should display multiple segments from different speakers as separate monologue blocks', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'First segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
            {
              start: 2.5,
              end: 5.0,
              text: 'Second segment',
              speaker_id: 'speaker_1',
              confidence: 0.92,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('First segment')).toBeInTheDocument();
      expect(screen.getByText('Second segment')).toBeInTheDocument();
      // Two different speakers = two monologue blocks
      expect(screen.getAllByTestId('transcript-segment')).toHaveLength(2);
    });

    it('should group consecutive segments from same speaker into one block', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'First sentence.',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
            {
              start: 2.5,
              end: 5.0,
              text: 'Second sentence.',
              speaker_id: 'speaker_0',
              confidence: 0.92,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      // Same speaker = one monologue block
      expect(screen.getAllByTestId('transcript-segment')).toHaveLength(1);
      expect(screen.getByText('First sentence.')).toBeInTheDocument();
      expect(screen.getByText('Second sentence.')).toBeInTheDocument();
    });

    it('should hide placeholder when segments exist', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(
        screen.queryByTestId('transcript-placeholder')
      ).not.toBeInTheDocument();
    });

    it('should show footer with segment count', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const footer = screen.getByTestId('transcript-footer');
      expect(footer).toHaveTextContent('1 segments');
    });
  });

  describe('Speaker Display', () => {
    it('should display speaker ID by default', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('speaker_0')).toBeInTheDocument();
    });

    it('should display custom speaker name from map', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: { speaker_0: 'Dungeon Master' },
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('Dungeon Master')).toBeInTheDocument();
    });

    it('should have speaker avatar that is clickable', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const speakerButton = screen.getByTestId('speaker-name');
      expect(speakerButton.tagName).toBe('BUTTON');
      expect(speakerButton).toHaveAttribute('title', expect.stringContaining('rename'));
    });
  });

  describe('Speaker Renaming', () => {
    it('should show input when speaker avatar clicked', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const speakerButton = screen.getByTestId('speaker-name');
      fireEvent.click(speakerButton);

      expect(screen.getByTestId('speaker-name-input')).toBeInTheDocument();
    });

    it('should update speaker name on Enter', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const speakerButton = screen.getByTestId('speaker-name');
      fireEvent.click(speakerButton);

      const input = screen.getByTestId('speaker-name-input');
      fireEvent.change(input, { target: { value: 'Player 1' } });
      fireEvent.keyDown(input, { key: 'Enter' });

      const { speakerMap } = useTranscriptStore.getState();
      expect(speakerMap['speaker_0']).toBe('Player 1');
    });

    it('should cancel editing on Escape', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const speakerButton = screen.getByTestId('speaker-name');
      fireEvent.click(speakerButton);

      const input = screen.getByTestId('speaker-name-input');
      fireEvent.change(input, { target: { value: 'Player 1' } });
      fireEvent.keyDown(input, { key: 'Escape' });

      // Should hide input
      expect(screen.queryByTestId('speaker-name-input')).not.toBeInTheDocument();

      // Should not update store
      const { speakerMap } = useTranscriptStore.getState();
      expect(speakerMap['speaker_0']).toBeUndefined();
    });
  });

  describe('Timestamps', () => {
    it('should display formatted timestamps', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 125.0, // 2:05
              end: 127.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('02:05')).toBeInTheDocument();
    });

    it('should format timestamps as MM:SS', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 65.0, // 1:05
              end: 70.0,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const timestamp = screen.getByTestId('segment-timestamp');
      expect(timestamp).toHaveTextContent('01:05');
    });
  });

  describe('Connection Status', () => {
    it('should show offline status by default', () => {
      render(<TranscriptViewer />);

      const status = screen.getByTestId('connection-status');
      expect(status).toHaveTextContent('Offline');
    });

    it('should show live status when connected', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const status = screen.getByTestId('connection-status');
      expect(status).toHaveTextContent('Live');
    });
  });

  describe('Accessibility', () => {
    it('should use semantic HTML', () => {
      const { container } = render(<TranscriptViewer />);
      const heading = container.querySelector('h2');
      expect(heading).toBeInTheDocument();
    });

    it('should have descriptive content in placeholder', () => {
      render(<TranscriptViewer />);
      expect(screen.getByTestId('transcript-placeholder')).toHaveTextContent(
        /speaker identification/i
      );
    });
  });

  describe('Smart Auto-Scroll', () => {
    it('should not show jump to latest button initially', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.queryByTestId('jump-to-latest')).not.toBeInTheDocument();
    });

    it('should show jump to latest button when user scrolls up', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const content = screen.getByTestId('transcript-content');

      // Simulate scroll event (user scrolled up)
      Object.defineProperty(content, 'scrollTop', { value: 0, writable: true });
      Object.defineProperty(content, 'scrollHeight', { value: 500, writable: true });
      Object.defineProperty(content, 'clientHeight', { value: 200, writable: true });

      fireEvent.scroll(content);

      expect(screen.getByTestId('jump-to-latest')).toBeInTheDocument();
    });

    it('should hide jump to latest button when clicked', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const content = screen.getByTestId('transcript-content');

      // Simulate scroll up
      Object.defineProperty(content, 'scrollTop', { value: 0, writable: true });
      Object.defineProperty(content, 'scrollHeight', { value: 500, writable: true });
      Object.defineProperty(content, 'clientHeight', { value: 200, writable: true });

      fireEvent.scroll(content);

      const jumpButton = screen.getByTestId('jump-to-latest');
      expect(jumpButton).toBeInTheDocument();

      // Click the button
      fireEvent.click(jumpButton);

      // Button should be hidden after click
      expect(screen.queryByTestId('jump-to-latest')).not.toBeInTheDocument();
    });
  });

  describe('Visual Distinction - Monologue Blocks', () => {
    it('should render monologue block for final segments', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Final segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const segment = screen.getByTestId('transcript-segment');
      expect(segment).toHaveClass('monologue-block');
      expect(segment).not.toHaveClass('has-interim');
    });

    it('should add has-interim class when block contains interim segment', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [],
          interimSegment: {
            start: 0.0,
            end: 2.5,
            text: 'Interim segment...',
            speaker_id: 'speaker_0',
            confidence: 0.75,
            is_overlap: false,
            is_final: false,
          },
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const segment = screen.getByTestId('transcript-segment');
      expect(segment).toHaveClass('monologue-block');
      expect(segment).toHaveClass('has-interim');
    });

    it('should render text spans with correct styling classes', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Final text',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: {
            start: 2.5,
            end: 5.0,
            text: 'Interim text...',
            speaker_id: 'speaker_0',
            confidence: 0.75,
            is_overlap: false,
            is_final: false,
          },
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      // Both in same block (same speaker)
      expect(screen.getAllByTestId('transcript-segment')).toHaveLength(1);
      expect(screen.getByText('Final text')).toBeInTheDocument();
      // Interim text has typewriter effect - check for cursor instead
      const textStream = screen.getByTestId('segment-text');
      expect(textStream.querySelector('.text-span.interim')).toBeInTheDocument();
      expect(textStream.querySelector('.typing-cursor')).toBeInTheDocument();
    });
  });

  describe('Stability Styling (Sliding Window Mode)', () => {
    it('should render stable text without tentative class', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Stable text',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
              stability: 'stable',
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const textSpan = screen.getByText('Stable text').closest('.text-span');
      expect(textSpan).toHaveClass('final');
      expect(textSpan).not.toHaveClass('tentative');
      expect(textSpan).toHaveAttribute('data-stability', 'stable');
    });

    it('should render tentative text with tentative class', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Tentative text',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
              stability: 'tentative',
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const textSpan = screen.getByText('Tentative text').closest('.text-span');
      expect(textSpan).toHaveClass('final');
      expect(textSpan).toHaveClass('tentative');
      expect(textSpan).toHaveAttribute('data-stability', 'tentative');
    });

    it('should render segments without stability as standard (no tentative class)', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'No stability field',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
              // No stability field - VAD-gated mode
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const textSpan = screen.getByText('No stability field').closest('.text-span');
      expect(textSpan).toHaveClass('final');
      expect(textSpan).not.toHaveClass('tentative');
    });

    it('should combine tentative and interim classes for tentative interim text', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [],
          interimSegment: {
            start: 0.0,
            end: 2.5,
            text: 'Tentative interim',
            speaker_id: 'speaker_0',
            confidence: 0.75,
            is_overlap: false,
            is_final: false,
            stability: 'tentative',
          },
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const textStream = screen.getByTestId('segment-text');
      const interimSpan = textStream.querySelector('.text-span.interim');
      expect(interimSpan).toBeInTheDocument();
      expect(interimSpan).toHaveClass('tentative');
      expect(interimSpan).toHaveAttribute('data-stability', 'tentative');
    });
  });

  describe('Speaker Rail', () => {
    it('should display speaker avatar with initial', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: { speaker_0: 'Alice' },
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      // Should show 'A' for Alice
      const avatar = screen.getByTestId('speaker-name');
      expect(avatar).toHaveTextContent('A');
    });

    it('should display number for unmapped speaker IDs', () => {
      act(() => {
        useTranscriptStore.setState({
          confirmedSegments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_2',
              confidence: 0.95,
              is_overlap: false,
              is_final: true,
            },
          ],
          interimSegment: null,
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      // Should show '2' for speaker_2
      const avatar = screen.getByTestId('speaker-name');
      expect(avatar).toHaveTextContent('2');
    });
  });
});
