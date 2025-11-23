/**
 * Hook to manage audio capture with DualSourceAudioCapture
 */

import { useEffect, useRef, useCallback } from 'react';
import { DualSourceAudioCapture } from '../lib/audioCapture';
import { useAudioStore } from '../store/audioStore';
import { AUDIO_CONFIG } from '../config/audio';

export function useAudioCapture() {
  const captureRef = useRef<DualSourceAudioCapture | null>(null);
  const {
    recordingState,
    setRecordingState,
    setAudioLevels,
    setPermissions,
    setError,
  } = useAudioStore();

  // Initialize capture instance
  useEffect(() => {
    captureRef.current = new DualSourceAudioCapture();

    return () => {
      // Cleanup on unmount
      captureRef.current?.stopCapture();
    };
  }, []);

  // Audio level monitoring
  useEffect(() => {
    if (!recordingState.isRecording) return;

    const interval = setInterval(() => {
      if (captureRef.current) {
        const levels = captureRef.current.getAudioLevel();
        setAudioLevels(levels);
      }
    }, 100); // Update levels 10 times per second

    return () => clearInterval(interval);
  }, [recordingState.isRecording, setAudioLevels]);

  const requestPermissions = useCallback(
    async (type: 'microphone' | 'system' | 'both') => {
      try {
        if (!captureRef.current) {
          throw new Error('Capture not initialized');
        }

        const permissions = await captureRef.current.requestPermissions(type);
        setPermissions(permissions);
        setError(null);

        return permissions;
      } catch (err) {
        const error = err instanceof Error ? err.message : 'Permission denied';
        setError(error);
        return { microphone: false, systemAudio: false };
      }
    },
    [setPermissions, setError]
  );

  const startCapture = useCallback(async () => {
    try {
      if (!captureRef.current) {
        throw new Error('Capture not initialized');
      }

      await captureRef.current.startCapture(AUDIO_CONFIG);

      setRecordingState({
        isRecording: true,
        isPaused: false,
        startTime: Date.now(),
        duration: 0,
      });
      setError(null);
    } catch (err) {
      const error = err instanceof Error ? err.message : 'Failed to start capture';
      setError(error);
      throw err;
    }
  }, [setRecordingState, setError]);

  const stopCapture = useCallback(async () => {
    try {
      if (!captureRef.current) return;

      await captureRef.current.stopCapture();

      setRecordingState({
        isRecording: false,
        isPaused: false,
        startTime: null,
        duration: 0,
      });
      setError(null);
    } catch (err) {
      const error = err instanceof Error ? err.message : 'Failed to stop capture';
      setError(error);
    }
  }, [setRecordingState, setError]);

  const setGain = useCallback(
    (settings: { microphone: number; system: number }) => {
      if (captureRef.current) {
        captureRef.current.setGain(settings);
      }
    },
    []
  );

  const getMixedStream = useCallback(() => {
    if (!captureRef.current) {
      throw new Error('Capture not initialized');
    }

    return captureRef.current.getMixedStream();
  }, []);

  return {
    isCapturing: recordingState.isRecording,
    requestPermissions,
    startCapture,
    stopCapture,
    setGain,
    getMixedStream,
  };
}
