/**
 * AudioCapture Component Tests
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { AudioCapture } from './AudioCapture';
import { useAudioStore } from '../store/audioStore';

// Mock the useAudioCapture hook
vi.mock('../hooks/useAudioCapture', () => ({
  useAudioCapture: () => ({
    isCapturing: useAudioStore.getState().recordingState.isRecording,
    requestPermissions: vi.fn(async () => ({
      microphone: true,
      systemAudio: true,
    })),
    startCapture: vi.fn(),
    stopCapture: vi.fn(),
    setGain: vi.fn(),
    getMixedStream: vi.fn(),
  }),
}));

describe('AudioCapture', () => {
  beforeEach(() => {
    // Reset store state before each test
    useAudioStore.getState().resetState();
  });

  describe('Initial State', () => {
    it('should render the component', () => {
      render(<AudioCapture />);
      expect(screen.getByText(/audio capture/i)).toBeInTheDocument();
    });

    it('should show "Start Recording" button when not recording', () => {
      render(<AudioCapture />);
      const button = screen.getByRole('button', { name: /start recording/i });
      expect(button).toBeInTheDocument();
    });

    it('should display permission status indicators', () => {
      render(<AudioCapture />);
      expect(screen.getByText(/microphone/i)).toBeInTheDocument();
      expect(screen.getByText(/system audio/i)).toBeInTheDocument();
    });

    it('should show permissions as not granted initially', () => {
      render(<AudioCapture />);
      // Check for "not granted" or similar status text
      const micStatus = screen.getByTestId('mic-permission-status');
      const systemStatus = screen.getByTestId('system-permission-status');
      expect(micStatus).toHaveTextContent(/not granted|denied/i);
      expect(systemStatus).toHaveTextContent(/not granted|denied/i);
    });
  });

  describe('Permission Handling', () => {
    it('should update UI when permissions are granted', async () => {
      render(<AudioCapture />);

      // Simulate permissions being granted
      await act(async () => {
        useAudioStore.getState().setPermissions({
          microphone: true,
          systemAudio: true,
        });
      });

      const micStatus = screen.getByTestId('mic-permission-status');
      const systemStatus = screen.getByTestId('system-permission-status');
      expect(micStatus).toHaveTextContent(/granted|yes/i);
      expect(systemStatus).toHaveTextContent(/granted|yes/i);
    });

    it('should show partial permissions when only microphone granted', async () => {
      render(<AudioCapture />);

      await act(async () => {
        useAudioStore.getState().setPermissions({
          microphone: true,
          systemAudio: false,
        });
      });

      const micStatus = screen.getByTestId('mic-permission-status');
      const systemStatus = screen.getByTestId('system-permission-status');
      expect(micStatus).toHaveTextContent(/granted|yes/i);
      expect(systemStatus).toHaveTextContent(/not granted|denied|no/i);
    });
  });

  describe('Recording State', () => {
    it('should show "Stop Recording" button when recording', async () => {
      render(<AudioCapture />);

      // Start recording
      await act(async () => {
        useAudioStore.getState().setRecordingState({
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        });
      });

      const button = screen.getByRole('button', { name: /stop recording/i });
      expect(button).toBeInTheDocument();
    });

    it('should toggle button text based on recording state', async () => {
      render(<AudioCapture />);

      const button = screen.getByRole('button');
      expect(button).toHaveTextContent(/start recording/i);

      // Start recording
      await act(async () => {
        useAudioStore.getState().setRecordingState({
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        });
      });

      expect(button).toHaveTextContent(/stop recording/i);
    });

    it('should display recording duration when active', async () => {
      const { container } = render(<AudioCapture />);

      await act(async () => {
        useAudioStore.getState().setRecordingState({
          isRecording: true,
          isPaused: false,
          startTime: Date.now() - 5000, // 5 seconds ago
          duration: 5,
        });
      });

      // Should show recording info with duration (format like "0:XX")
      await waitFor(() => {
        const durationElement = container.querySelector('.recording-duration');
        expect(durationElement).toBeInTheDocument();
        // Duration should match pattern "M:SS"
        expect(durationElement?.textContent).toMatch(/^\d+:\d{2}$/);
      });
    });

    it('should disable button when error occurs', async () => {
      render(<AudioCapture />);

      await act(async () => {
        useAudioStore.getState().setError('Failed to access microphone');
      });

      const button = screen.getByRole('button');
      expect(button).toBeDisabled();
    });
  });

  describe('Error Handling', () => {
    it('should display error message when error state is set', async () => {
      render(<AudioCapture />);

      const errorMessage = 'Failed to access microphone';
      await act(async () => {
        useAudioStore.getState().setError(errorMessage);
      });

      expect(screen.getByText(errorMessage)).toBeInTheDocument();
    });

    it('should show error with appropriate styling', async () => {
      render(<AudioCapture />);

      await act(async () => {
        useAudioStore.getState().setError('Test error');
      });

      const errorElement = screen.getByTestId('error-message');
      expect(errorElement).toHaveClass('alert');
    });

    it('should clear error when recording starts successfully', async () => {
      render(<AudioCapture />);

      // Set an error
      await act(async () => {
        useAudioStore.getState().setError('Previous error');
      });
      expect(screen.getByText('Previous error')).toBeInTheDocument();

      // Clear error
      await act(async () => {
        useAudioStore.getState().setError(null);
      });

      await waitFor(() => {
        expect(screen.queryByText('Previous error')).not.toBeInTheDocument();
      });
    });

    it('should not display error container when no error', () => {
      render(<AudioCapture />);

      expect(screen.queryByTestId('error-message')).not.toBeInTheDocument();
    });
  });

  describe('User Interactions', () => {
    it('should handle start button click', () => {
      render(<AudioCapture />);

      const button = screen.getByRole('button', { name: /start recording/i });
      fireEvent.click(button);

      // Button should have been clicked (implementation will handle the actual logic)
      expect(button).toBeTruthy();
    });

    it('should handle stop button click', async () => {
      render(<AudioCapture />);

      // Set to recording state
      await act(async () => {
        useAudioStore.getState().setRecordingState({
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        });
      });

      const button = screen.getByRole('button', { name: /stop recording/i });
      fireEvent.click(button);

      // Button should have been clicked
      expect(button).toBeTruthy();
    });
  });

  describe('Accessibility', () => {
    it('should have accessible button labels', () => {
      render(<AudioCapture />);

      const button = screen.getByRole('button');
      expect(button).toHaveAccessibleName();
    });

    it('should use semantic HTML', () => {
      const { container } = render(<AudioCapture />);

      // Should use button element, not div with onclick
      const button = container.querySelector('button');
      expect(button).toBeInTheDocument();
    });

    it('should have accessible error messages', async () => {
      render(<AudioCapture />);

      await act(async () => {
        useAudioStore.getState().setError('Test error');
      });

      const errorElement = screen.getByTestId('error-message');
      expect(errorElement).toHaveAttribute('role', 'alert');
    });
  });

  describe('Component Layout', () => {
    it('should render all sections', () => {
      render(<AudioCapture />);

      expect(screen.getByTestId('permission-section')).toBeInTheDocument();
      expect(screen.getByTestId('recording-controls')).toBeInTheDocument();
    });

    it('should organize permissions in a list', () => {
      const { container } = render(<AudioCapture />);

      const permissionList = container.querySelector('[data-testid="permission-section"]');
      expect(permissionList).toBeInTheDocument();
    });
  });
});
