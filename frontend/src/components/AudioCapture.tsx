/**
 * AudioCapture Component - Main control panel for audio recording
 */

import { useCallback, useEffect, useState } from 'react';
import { useAudioCapture } from '../hooks/useAudioCapture';
import { useAudioStore } from '../store/audioStore';

export function AudioCapture() {
  const {
    isCapturing,
    requestPermissions,
    startCapture,
    stopCapture,
  } = useAudioCapture();

  const { recordingState, permissions, error } = useAudioStore();
  const [duration, setDuration] = useState(0);

  // Update duration timer
  useEffect(() => {
    if (!recordingState.isRecording || !recordingState.startTime) {
      return;
    }

    // Initialize duration immediately
    const updateDuration = () => {
      const elapsed = Math.floor((Date.now() - recordingState.startTime!) / 1000);
      setDuration(elapsed);
    };

    // Update immediately and then every second
    updateDuration();
    const interval = setInterval(updateDuration, 1000);

    return () => {
      clearInterval(interval);
      setDuration(0);
    };
  }, [recordingState.isRecording, recordingState.startTime]);

  const handleToggleRecording = useCallback(async () => {
    try {
      if (isCapturing) {
        await stopCapture();
      } else {
        // Request permissions if not already granted
        if (!permissions.microphone && !permissions.systemAudio) {
          // Request both - gracefully degrades if one fails
          await requestPermissions('both');
        }
        await startCapture();
      }
    } catch (err) {
      console.error('Failed to toggle recording:', err);
    }
  }, [isCapturing, permissions, requestPermissions, startCapture, stopCapture]);

  const formatDuration = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="audio-capture">
      <h2>Audio Capture</h2>

      {/* Error Display */}
      {error && (
        <div
          className="error-message alert"
          data-testid="error-message"
          role="alert"
        >
          {error}
        </div>
      )}

      {/* Permission Status Section */}
      <div className="permission-section" data-testid="permission-section">
        <h3>Permissions</h3>
        <div className="permission-list">
          <div className="permission-item">
            <span className="permission-label">Microphone:</span>
            <span
              className={`permission-status ${permissions.microphone ? 'granted' : 'denied'}`}
              data-testid="mic-permission-status"
            >
              {permissions.microphone ? 'Granted' : 'Not Granted'}
            </span>
          </div>
          <div className="permission-item">
            <span className="permission-label">System Audio:</span>
            <span
              className={`permission-status ${permissions.systemAudio ? 'granted' : 'denied'}`}
              data-testid="system-permission-status"
            >
              {permissions.systemAudio ? 'Granted' : 'Not Granted'}
            </span>
          </div>
        </div>
        <p className="permission-hint">
          Screen share is used to capture Discord and game audio.
        </p>
      </div>

      {/* Recording Controls Section */}
      <div className="recording-controls" data-testid="recording-controls">
        <button
          onClick={handleToggleRecording}
          disabled={!!error}
          className={`record-button ${isCapturing ? 'recording' : ''}`}
          aria-label={isCapturing ? 'Stop Recording' : 'Start Recording'}
        >
          {isCapturing ? 'Stop Recording' : 'Start Recording'}
        </button>

        {recordingState.isRecording && (
          <div className="recording-info">
            <span className="recording-indicator">●</span>
            <span className="recording-duration">{formatDuration(duration)}</span>
          </div>
        )}
      </div>

      {/* Status Information */}
      {!recordingState.isRecording && (
        <div className="capture-status">
          <p>
            {permissions.microphone && permissions.systemAudio
              ? 'Ready to record. Click "Start Recording" to begin.'
              : 'Click "Start Recording" to request audio permissions.'}
          </p>
        </div>
      )}
    </div>
  );
}
