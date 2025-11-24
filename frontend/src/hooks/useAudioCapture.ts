/**
 * Hook to manage audio capture with DualSourceAudioCapture
 */

import { useEffect, useCallback } from 'react';
import { DualSourceAudioCapture } from '../lib/audioCapture';
import { useAudioStore } from '../store/audioStore';
import { AUDIO_CONFIG } from '../config/audio';

export function useAudioCapture() {
  const {
    recordingState,
    captureInstance,
    setRecordingState,
    setAudioLevels,
    setPermissions,
    setError,
    setCaptureReady,
    setCaptureInstance,
  } = useAudioStore();

  // Initialize capture instance once in the store
  useEffect(() => {
    if (!captureInstance) {
      const instance = new DualSourceAudioCapture();
      setCaptureInstance(instance);
    }

    return () => {
      // Don't cleanup here - let the app unmount handle it
    };
  }, [captureInstance, setCaptureInstance]);

  // Audio level monitoring
  useEffect(() => {
    if (!recordingState.isRecording || !captureInstance) return;

    const interval = setInterval(() => {
      if (captureInstance) {
        const levels = captureInstance.getAudioLevel();
        setAudioLevels(levels);
      }
    }, 100); // Update levels 10 times per second

    return () => clearInterval(interval);
  }, [recordingState.isRecording, captureInstance, setAudioLevels]);

  const requestPermissions = useCallback(
    async (type: 'microphone' | 'system' | 'both') => {
      try {
        if (!captureInstance) {
          throw new Error('Capture not initialized');
        }

        const permissions = await captureInstance.requestPermissions(type);
        setPermissions(permissions);
        setError(null);

        return permissions;
      } catch (err) {
        const error = err instanceof Error ? err.message : 'Permission denied';
        setError(error);
        return { microphone: false, systemAudio: false };
      }
    },
    [captureInstance, setPermissions, setError]
  );

  const startCapture = useCallback(async () => {
    try {
      if (!captureInstance) {
        throw new Error('Capture not initialized');
      }

      await captureInstance.startCapture(AUDIO_CONFIG);

      setRecordingState({
        isRecording: true,
        isPaused: false,
        startTime: Date.now(),
        duration: 0,
      });
      setCaptureReady(true);
      setError(null);
    } catch (err) {
      const error = err instanceof Error ? err.message : 'Failed to start capture';
      setError(error);
      throw err;
    }
  }, [captureInstance, setRecordingState, setCaptureReady, setError]);

  const stopCapture = useCallback(async () => {
    try {
      if (!captureInstance) return;

      await captureInstance.stopCapture();

      setRecordingState({
        isRecording: false,
        isPaused: false,
        startTime: null,
        duration: 0,
      });
      setCaptureReady(false);
      setError(null);
    } catch (err) {
      const error = err instanceof Error ? err.message : 'Failed to stop capture';
      setError(error);
    }
  }, [captureInstance, setRecordingState, setCaptureReady, setError]);

  const setGain = useCallback(
    (settings: { microphone: number; system: number }) => {
      if (captureInstance) {
        captureInstance.setGain(settings);
      }
    },
    [captureInstance]
  );

  const getMixedStream = useCallback(() => {
    if (!captureInstance) {
      throw new Error('Capture not initialized');
    }

    return captureInstance.getMixedStream();
  }, [captureInstance]);

  return {
    isCapturing: recordingState.isRecording,
    requestPermissions,
    startCapture,
    stopCapture,
    setGain,
    getMixedStream,
  };
}
