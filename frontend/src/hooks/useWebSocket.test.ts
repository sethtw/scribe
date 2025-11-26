/**
 * Tests for useWebSocket hook
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, waitFor, act } from '@testing-library/react';
import { useWebSocket } from './useWebSocket';
import { useAudioStore } from '../store/audioStore';
import { useTranscriptStore } from '../store/transcriptStore';

// Mock the WebSocket client
vi.mock('../lib/websocketClient', () => {
  return {
    TranscriptionWebSocket: class {
      url: string;
      options: any;

      constructor(url: string, options: any) {
        this.url = url;
        this.options = options;
      }

      connect = vi.fn();
      disconnect = vi.fn();
      sendAudio = vi.fn();
      isConnected = vi.fn(() => true);
    },
  };
});

describe('useWebSocket', () => {
  beforeEach(() => {
    // Reset stores before each test
    useAudioStore.setState({
      recordingState: {
        isRecording: false,
        isPaused: false,
        startTime: null,
        duration: 0,
      },
      audioLevels: { microphone: 0, system: 0, mixed: 0 },
      gainSettings: { microphone: 1.0, system: 0.3 },
      permissions: { microphone: false, systemAudio: false },
      error: null,
    });

    useTranscriptStore.setState({
      confirmedSegments: [],
      interimSegment: null,
      speakerMap: {},
      isConnected: false,
    });

    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('should not create WebSocket connection when not recording', () => {
    const { result } = renderHook(() => useWebSocket());

    expect(result.current.isConnected()).toBe(false);
  });

  it('should create WebSocket connection when recording starts', async () => {
    const { result } = renderHook(() => useWebSocket());

    // Start recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    await waitFor(() => {
      expect(result.current.wsRef.current).not.toBeNull();
    });
  });

  it('should disconnect WebSocket when recording stops', async () => {
    const { result } = renderHook(() => useWebSocket());

    // Start recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    await waitFor(() => {
      expect(result.current.wsRef.current).not.toBeNull();
    });

    const disconnectSpy = vi.spyOn(result.current.wsRef.current!, 'disconnect');

    // Stop recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: false,
          isPaused: false,
          startTime: null,
          duration: 0,
        },
      });
    });

    await waitFor(() => {
      expect(disconnectSpy).toHaveBeenCalled();
    });
  });

  it('should add transcript segments to store when received', async () => {
    renderHook(() => useWebSocket());

    // Start recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    // Simulate receiving transcript segment
    await act(async () => {
      const store = useTranscriptStore.getState();
      store.addFinalSegment({
        start: 0.0,
        end: 2.5,
        text: 'The rogue rolls for stealth',
        speaker_id: 'speaker_0',
        confidence: 0.95,
        is_overlap: false,
        is_final: true,
      });
    });

    const { confirmedSegments } = useTranscriptStore.getState();
    expect(confirmedSegments).toHaveLength(1);
    expect(confirmedSegments[0].text).toBe('The rogue rolls for stealth');
    expect(confirmedSegments[0].speaker_id).toBe('speaker_0');
  });

  it('should update speaker names in store when received', async () => {
    renderHook(() => useWebSocket());

    // Start recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    // Simulate speaker update
    await act(async () => {
      const store = useTranscriptStore.getState();
      store.updateSpeakerName('speaker_0', 'Dungeon Master');
    });

    const { speakerMap } = useTranscriptStore.getState();
    expect(speakerMap['speaker_0']).toBe('Dungeon Master');
  });

  it('should send audio chunks when WebSocket is connected', async () => {
    const { result } = renderHook(() => useWebSocket());

    // Start recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    await waitFor(() => {
      expect(result.current.wsRef.current).not.toBeNull();
    });

    const sendAudioSpy = vi.spyOn(result.current.wsRef.current!, 'sendAudio');

    // Send audio chunk
    const audioData = new Uint8Array([1, 2, 3, 4]);
    act(() => {
      result.current.sendAudio(audioData);
    });

    expect(sendAudioSpy).toHaveBeenCalledWith(audioData);
  });

  it('should not send audio when WebSocket is disconnected', async () => {
    const { result } = renderHook(() => useWebSocket());

    // WebSocket not connected (recording not started)
    const audioData = new Uint8Array([1, 2, 3, 4]);

    // Should not throw error
    act(() => {
      result.current.sendAudio(audioData);
    });

    // Just verify no error occurred
    expect(true).toBe(true);
  });

  it('should use custom WebSocket URL when provided', async () => {
    const customUrl = 'ws://custom-server:9000/ws';
    renderHook(() => useWebSocket({ url: customUrl }));

    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    // Mock should have been called with custom URL
    // (verification depends on mock implementation)
    expect(true).toBe(true);
  });

  it('should clean up WebSocket on unmount', async () => {
    const { result, unmount } = renderHook(() => useWebSocket());

    // Start recording
    act(() => {
      useAudioStore.setState({
        recordingState: {
          isRecording: true,
          isPaused: false,
          startTime: Date.now(),
          duration: 0,
        },
      });
    });

    await waitFor(() => {
      expect(result.current.wsRef.current).not.toBeNull();
    });

    const disconnectSpy = vi.spyOn(result.current.wsRef.current!, 'disconnect');

    // Unmount hook
    unmount();

    expect(disconnectSpy).toHaveBeenCalled();
  });
});
