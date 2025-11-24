/**
 * TranscriptViewer Component Tests
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import { TranscriptViewer } from './TranscriptViewer';
import { useTranscriptStore } from '../store/transcriptStore';

describe('TranscriptViewer', () => {
  beforeEach(() => {
    // Reset store before each test
    useTranscriptStore.setState({
      segments: [],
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
        screen.getByText(/transcripts will appear here/i)
      ).toBeInTheDocument();
    });

    it('should show informative message', () => {
      render(<TranscriptViewer />);
      expect(screen.getByText(/live sessions/i)).toBeInTheDocument();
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
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'The rogue rolls for stealth',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('The rogue rolls for stealth')).toBeInTheDocument();
    });

    it('should display multiple segments', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'First segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
            {
              start: 2.5,
              end: 5.0,
              text: 'Second segment',
              speaker_id: 'speaker_1',
              confidence: 0.92,
              is_overlap: false,
            },
          ],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('First segment')).toBeInTheDocument();
      expect(screen.getByText('Second segment')).toBeInTheDocument();
      expect(screen.getAllByTestId('transcript-segment')).toHaveLength(2);
    });

    it('should hide placeholder when segments exist', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(
        screen.queryByText(/transcripts will appear here/i)
      ).not.toBeInTheDocument();
    });

    it('should show footer with segment count', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test segment',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
          speakerMap: { speaker_0: 'Dungeon Master' },
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByText('Dungeon Master')).toBeInTheDocument();
    });

    it('should make speaker name clickable', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const speakerButton = screen.getByTestId('speaker-name');
      expect(speakerButton.tagName).toBe('BUTTON');
      expect(speakerButton).toHaveAttribute('title', 'Click to rename speaker');
    });
  });

  describe('Speaker Renaming', () => {
    it('should show input when speaker name clicked', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
          segments: [
            {
              start: 125.0, // 2:05
              end: 127.5,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
          segments: [
            {
              start: 65.0, // 1:05
              end: 70.0,
              text: 'Test',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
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
    it('should show disconnected status by default', () => {
      render(<TranscriptViewer />);

      const status = screen.getByTestId('connection-status');
      expect(status).toHaveTextContent('Disconnected');
    });

    it('should show connected status when connected', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      const status = screen.getByTestId('connection-status');
      expect(status).toHaveTextContent('Connected');
    });
  });

  describe('Confidence Warnings', () => {
    it('should show warning for low confidence segments', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Uncertain text',
              speaker_id: 'speaker_0',
              confidence: 0.6,
              is_overlap: false,
            },
          ],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.getByTestId('confidence-warning')).toBeInTheDocument();
      expect(screen.getByText(/Low confidence \(60%\)/i)).toBeInTheDocument();
    });

    it('should not show warning for high confidence segments', () => {
      act(() => {
        useTranscriptStore.setState({
          segments: [
            {
              start: 0.0,
              end: 2.5,
              text: 'Confident text',
              speaker_id: 'speaker_0',
              confidence: 0.95,
              is_overlap: false,
            },
          ],
          speakerMap: {},
          isConnected: true,
        });
      });

      render(<TranscriptViewer />);

      expect(screen.queryByTestId('confidence-warning')).not.toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should use semantic HTML', () => {
      const { container } = render(<TranscriptViewer />);
      const heading = container.querySelector('h2');
      expect(heading).toBeInTheDocument();
    });

    it('should have descriptive content', () => {
      render(<TranscriptViewer />);
      expect(screen.getByTestId('transcript-placeholder')).toHaveTextContent(
        /live sessions/i
      );
    });
  });
});
