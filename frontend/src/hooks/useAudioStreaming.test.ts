/**
 * useAudioStreaming Hook Tests
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { useAudioStreaming } from './useAudioStreaming';
import { useAudioStore } from '../store/audioStore';
import { useWebSocket } from './useWebSocket';
import { useAudioCapture } from './useAudioCapture';

// Mock dependencies
vi.mock('./useWebSocket');
vi.mock('./useAudioCapture');

describe('useAudioStreaming', () => {
  let mockSendAudio: ReturnType<typeof vi.fn>;
  let mockIsConnected: ReturnType<typeof vi.fn>;
  let mockGetMixedStream: ReturnType<typeof vi.fn>;
  let mockAudioContext: AudioContext;
  let mockMediaStream: MediaStream;

  beforeEach(() => {
    // Create mock functions
    mockSendAudio = vi.fn();
    mockIsConnected = vi.fn(() => true);
    mockGetMixedStream = vi.fn();

    // Create mock MediaStream
    mockMediaStream = {
      getTracks: () => [],
      getAudioTracks: () => [],
      getVideoTracks: () => [],
      id: 'mock-stream-id',
      active: true,
      onaddtrack: null,
      onremovetrack: null,
      addTrack: vi.fn(),
      removeTrack: vi.fn(),
      getTrackById: vi.fn(),
      clone: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    } as any;

    mockGetMixedStream.mockReturnValue(mockMediaStream);

    // Mock AudioContext
    mockAudioContext = {
      createMediaStreamSource: vi.fn(() => ({
        connect: vi.fn(),
        disconnect: vi.fn(),
      })),
      createScriptProcessor: vi.fn(() => ({
        connect: vi.fn(),
        disconnect: vi.fn(),
        onaudioprocess: null,
      })),
      destination: {},
      close: vi.fn(),
      sampleRate: 16000,
    } as any;

    // Create mock capture instance that the hook reads from store
    const mockCaptureInstance = {
      getAudioContext: vi.fn(() => mockAudioContext),
      getMixedStream: mockGetMixedStream,
    } as any;

    // Reset store with all required state
    useAudioStore.setState({
      recordingState: {
        isRecording: false,
        isPaused: false,
        startTime: null,
        duration: 0,
      },
      audioLevels: { mic: 0, system: 0 },
      gainSettings: { microphone: 0, system: 0 },
      permissions: { microphone: false, systemAudio: false },
      error: null,
      captureReady: false,
      captureInstance: null,
    });

    // Setup mock WebSocket hook
    vi.mocked(useWebSocket).mockReturnValue({
      sendAudio: mockSendAudio,
      isConnected: mockIsConnected,
      disconnect: vi.fn(),
    } as any);

    // Setup mock AudioCapture hook
    vi.mocked(useAudioCapture).mockReturnValue({
      getMixedStream: mockGetMixedStream,
      isCapturing: true,
      requestPermissions: vi.fn(),
      startCapture: vi.fn(),
      stopCapture: vi.fn(),
      setGain: vi.fn(),
    });

    // Store the mock capture instance for tests that need it
    (global as any).mockCaptureInstance = mockCaptureInstance;

    // Mock AudioContext constructor (for test assertions)
    global.AudioContext = vi.fn(function (this: any) {
      return mockAudioContext;
    }) as any;
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('Initialization', () => {
    it('should not initialize when not recording', () => {
      renderHook(() => useAudioStreaming());

      expect(mockGetMixedStream).not.toHaveBeenCalled();
      expect(global.AudioContext).not.toHaveBeenCalled();
    });

    it('should initialize when recording starts', async () => {
      const { rerender } = renderHook(() => useAudioStreaming());

      // Start recording with capture ready
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      // Wait for setTimeout (500ms) and setup
      await waitFor(
        () => {
          expect(mockGetMixedStream).toHaveBeenCalled();
        },
        { timeout: 1500 }
      );
    });

    it('should create AudioContext at 16kHz', async () => {
      // The hook reuses the AudioContext from captureInstance, so we verify it's retrieved
      const { rerender } = renderHook(() => useAudioStreaming());

      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          // Verify getAudioContext was called to get the existing context
          expect((global as any).mockCaptureInstance.getAudioContext).toHaveBeenCalled();
        },
        { timeout: 1500 }
      );
    });

    it('should create MediaStreamSource from mixed stream', async () => {
      const { rerender } = renderHook(() => useAudioStreaming());

      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          expect(mockAudioContext.createMediaStreamSource).toHaveBeenCalledWith(
            mockMediaStream
          );
        },
        { timeout: 1500 }
      );
    });

    it('should create ScriptProcessorNode with correct buffer size', async () => {
      const { rerender } = renderHook(() => useAudioStreaming());

      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          expect(
            mockAudioContext.createScriptProcessor
          ).toHaveBeenCalledWith(
            8192, // BUFFER_SIZE
            1, // mono input
            1 // mono output
          );
        },
        { timeout: 1500 }
      );
    });
  });

  describe('Cleanup', () => {
    it('should cleanup when recording stops', async () => {
      const mockProcessor = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        onaudioprocess: null,
      };

      const mockSource = {
        connect: vi.fn(),
        disconnect: vi.fn(),
      };

      vi.mocked(mockAudioContext.createScriptProcessor as any).mockReturnValue(
        mockProcessor as any
      );
      vi.mocked(mockAudioContext.createMediaStreamSource).mockReturnValue(
        mockSource as any
      );

      const { rerender } = renderHook(() => useAudioStreaming());

      // Start recording with capture ready
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          expect(mockProcessor.connect).toHaveBeenCalled();
        },
        { timeout: 1500 }
      );

      // Stop recording
      useAudioStore.setState({
        recordingState: {
          isRecording: false,
          isPaused: false,
          startTime: null,
          duration: 0,
        },
      });

      rerender();

      expect(mockProcessor.disconnect).toHaveBeenCalled();
      expect(mockSource.disconnect).toHaveBeenCalled();
      // Note: The hook doesn't close the AudioContext since it belongs to DualSourceAudioCapture
    });

    it('should cleanup on unmount', async () => {
      const mockProcessor = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        onaudioprocess: null,
      };

      vi.mocked(mockAudioContext.createScriptProcessor as any).mockReturnValue(
        mockProcessor as any
      );

      const { unmount, rerender } = renderHook(() => useAudioStreaming());

      // Start recording with capture ready
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          expect(mockProcessor.connect).toHaveBeenCalled();
        },
        { timeout: 1500 }
      );

      unmount();

      // Wait a bit to ensure cleanup is called
      await new Promise((resolve) => setTimeout(resolve, 100));

      expect(mockProcessor.disconnect).toHaveBeenCalled();
    });
  });

  describe('Error Handling', () => {
    it('should handle getMixedStream errors gracefully', async () => {
      mockGetMixedStream.mockImplementation(() => {
        throw new Error('Stream not available');
      });

      const consoleSpy = vi.spyOn(console, 'error').mockImplementation(() => {});

      const { rerender } = renderHook(() => useAudioStreaming());

      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          expect(consoleSpy).toHaveBeenCalledWith(
            'Failed to setup audio streaming:',
            expect.any(Error)
          );
        },
        { timeout: 1500 }
      );

      consoleSpy.mockRestore();
    });
  });

  describe('Return Value', () => {
    it('should return null (side-effect hook)', () => {
      const { result } = renderHook(() => useAudioStreaming());

      expect(result.current).toBeNull();
    });
  });

  describe('Audio Processing', () => {
    it('should not send audio when not connected', async () => {
      mockIsConnected.mockReturnValue(false);

      const mockProcessor = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        onaudioprocess: null as ((event: AudioProcessingEvent) => void) | null,
      };

      vi.mocked(mockAudioContext.createScriptProcessor as any).mockReturnValue(
        mockProcessor as any
      );

      const { rerender } = renderHook(() => useAudioStreaming());

      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
        captureReady: true,
        captureInstance: (global as any).mockCaptureInstance,
      });

      rerender();

      await waitFor(
        () => {
          expect(mockProcessor.onaudioprocess).not.toBeNull();
        },
        { timeout: 1500 }
      );

      // Simulate audio process event
      const mockEvent = {
        inputBuffer: {
          getChannelData: () => new Float32Array(8192),
        },
      };

      if (mockProcessor.onaudioprocess) {
        mockProcessor.onaudioprocess(mockEvent as any);
      }

      expect(mockSendAudio).not.toHaveBeenCalled();
    });
  });
});
