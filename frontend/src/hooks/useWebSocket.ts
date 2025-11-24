/**
 * Hook to manage WebSocket connection for real-time transcription
 */

import { useEffect, useRef, useCallback } from 'react';
import { TranscriptionWebSocket, type TranscriptSegment } from '../lib/websocketClient';
import { useTranscriptStore } from '../store/transcriptStore';
import { useAudioStore } from '../store/audioStore';

const DEFAULT_WS_URL = 'ws://localhost:8000/ws';

interface UseWebSocketOptions {
  /** WebSocket server URL (default: ws://localhost:8000/ws) */
  url?: string;
  /** Enable automatic reconnection (default: true) */
  autoReconnect?: boolean;
}

export function useWebSocket(options: UseWebSocketOptions = {}) {
  const { url = DEFAULT_WS_URL, autoReconnect = true } = options;

  const wsRef = useRef<TranscriptionWebSocket | null>(null);
  const { recordingState } = useAudioStore();
  const { addSegment, setConnected, updateSpeakerName } = useTranscriptStore();

  // Initialize WebSocket connection
  useEffect(() => {
    // Only connect when recording is active
    if (!recordingState.isRecording) {
      // Disconnect if recording stopped
      if (wsRef.current) {
        wsRef.current.disconnect();
        wsRef.current = null;
      }
      return;
    }

    // Create WebSocket connection
    const ws = new TranscriptionWebSocket(url, {
      onTranscript: handleTranscript,
      onSpeakerUpdate: handleSpeakerUpdate,
      onStatus: handleStatus,
      onError: handleError,
      onConnectionChange: setConnected,
      reconnectInterval: autoReconnect ? 1000 : undefined,
      maxReconnectInterval: autoReconnect ? 8000 : undefined,
    });

    wsRef.current = ws;

    return () => {
      // Cleanup on unmount or when recording stops
      ws.disconnect();
      wsRef.current = null;
    };
  }, [recordingState.isRecording, url, autoReconnect, setConnected]);

  // Transcript segment handler
  const handleTranscript = useCallback(
    (segment: TranscriptSegment) => {
      console.log('Received transcript:', segment);

      // Convert TranscriptSegment to AlignedSegment and add to store
      addSegment({
        start: segment.start_time,
        end: segment.end_time,
        text: segment.text,
        speaker_id: segment.speaker_id,
        confidence: segment.confidence,
        is_overlap: false, // TODO: detect overlaps in backend
      });
    },
    [addSegment]
  );

  // Speaker update handler
  const handleSpeakerUpdate = useCallback(
    (update: { speaker_id: string; name: string }) => {
      console.log('Received speaker update:', update);
      updateSpeakerName(update.speaker_id, update.name);
    },
    [updateSpeakerName]
  );

  // Status update handler
  const handleStatus = useCallback((update: { status: string; message: string }) => {
    console.log('WebSocket status:', update.status, '-', update.message);
  }, []);

  // Error handler
  const handleError = useCallback((message: string) => {
    console.error('WebSocket error:', message);
  }, []);

  // Send audio chunk to server
  const sendAudio = useCallback((audioData: Uint8Array) => {
    if (wsRef.current && wsRef.current.isConnected()) {
      wsRef.current.sendAudio(audioData);
    }
  }, []);

  // Get connection status
  const isConnected = useCallback(() => {
    return wsRef.current?.isConnected() ?? false;
  }, []);

  return {
    sendAudio,
    isConnected,
    wsRef,
  };
}
