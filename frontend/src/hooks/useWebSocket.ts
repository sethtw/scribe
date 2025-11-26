/**
 * Hook to manage WebSocket connection for real-time transcription
 *
 * Integrates:
 * - Hallucination filtering (silence gate)
 * - Routing based on is_final flag
 * - React StrictMode safe (prevents duplicate connections)
 */

import { useEffect, useRef, useCallback } from 'react';
import { TranscriptionWebSocket, type TranscriptSegment } from '../lib/websocketClient';
import { useTranscriptStore } from '../store/transcriptStore';
import { useAudioStore } from '../store/audioStore';
import { isHallucination } from '../utils/silenceGate';
import type { AlignedSegment } from '../types/transcript';

const DEFAULT_WS_URL = 'ws://localhost:8080/ws';

interface UseWebSocketOptions {
  /** WebSocket server URL (default: ws://localhost:8000/ws) */
  url?: string;
  /** Enable automatic reconnection (default: true) */
  autoReconnect?: boolean;
}

// Track connection state outside of component to survive StrictMode double-mount
let activeConnection: TranscriptionWebSocket | null = null;
let connectionRefCount = 0;

export function useWebSocket(options: UseWebSocketOptions = {}) {
  const { url = DEFAULT_WS_URL, autoReconnect = true } = options;

  const wsRef = useRef<TranscriptionWebSocket | null>(null);
  const { recordingState } = useAudioStore();
  const { addFinalSegment, setInterimSegment, setConnected, updateSpeakerName } = useTranscriptStore();

  // Store callbacks in refs to avoid stale closures and unnecessary effect re-runs
  const addFinalSegmentRef = useRef(addFinalSegment);
  const setInterimSegmentRef = useRef(setInterimSegment);
  const setConnectedRef = useRef(setConnected);
  const updateSpeakerNameRef = useRef(updateSpeakerName);

  // Keep refs updated
  addFinalSegmentRef.current = addFinalSegment;
  setInterimSegmentRef.current = setInterimSegment;
  setConnectedRef.current = setConnected;
  updateSpeakerNameRef.current = updateSpeakerName;

  // Initialize WebSocket connection
  useEffect(() => {
    // Only connect when recording is active
    if (!recordingState.isRecording) {
      // Disconnect if recording stopped and we own the connection
      if (wsRef.current && wsRef.current === activeConnection) {
        connectionRefCount--;
        if (connectionRefCount <= 0) {
          wsRef.current.disconnect();
          activeConnection = null;
          connectionRefCount = 0;
        }
        wsRef.current = null;
      }
      return;
    }

    // Reuse existing connection if available (handles React StrictMode double-mount)
    if (activeConnection && activeConnection.isConnected()) {
      console.log('Reusing existing WebSocket connection');
      wsRef.current = activeConnection;
      connectionRefCount++;
      return () => {
        connectionRefCount--;
        if (connectionRefCount <= 0 && wsRef.current) {
          wsRef.current.disconnect();
          activeConnection = null;
          connectionRefCount = 0;
        }
        wsRef.current = null;
      };
    }

    // Transcript segment handler - routes to confirmed or interim based on is_final
    // Applies hallucination filtering before adding to store
    const handleTranscript = (segment: TranscriptSegment) => {
      // Convert TranscriptSegment to AlignedSegment
      const alignedSegment: AlignedSegment = {
        start: segment.start_time,
        end: segment.end_time,
        text: segment.text,
        speaker_id: segment.speaker_id,
        confidence: segment.confidence,
        is_overlap: false, // TODO: detect overlaps in backend
        is_final: segment.is_final,
      };

      // Apply hallucination filter to final segments
      // (interim segments are transient and get replaced, so filtering is less critical)
      if (segment.is_final) {
        if (isHallucination(alignedSegment)) {
          console.log('Filtered hallucination:', segment.text);
          setInterimSegmentRef.current(null); // Clear interim even if filtered
          return;
        }

        addFinalSegmentRef.current(alignedSegment);
        setInterimSegmentRef.current(null); // Clear interim when final arrives
      } else {
        // For interim segments, still check for obvious hallucinations
        // but be more lenient since they're temporary
        if (isHallucination(alignedSegment) && alignedSegment.confidence < 0.5) {
          // Only filter interim if very low confidence hallucination
          return;
        }
        setInterimSegmentRef.current(alignedSegment);
      }
    };

    // Speaker update handler
    const handleSpeakerUpdate = (update: { speaker_id: string; name: string }) => {
      console.log('Received speaker update:', update);
      updateSpeakerNameRef.current(update.speaker_id, update.name);
    };

    // Status update handler
    const handleStatus = (update: { status: string; message: string }) => {
      console.log('WebSocket status:', update.status, '-', update.message);
    };

    // Error handler
    const handleError = (message: string) => {
      console.error('WebSocket error:', message);
    };

    // Connection change handler
    const handleConnectionChange = (connected: boolean) => {
      setConnectedRef.current(connected);
    };

    // Create WebSocket connection
    const ws = new TranscriptionWebSocket(url, {
      onTranscript: handleTranscript,
      onSpeakerUpdate: handleSpeakerUpdate,
      onStatus: handleStatus,
      onError: handleError,
      onConnectionChange: handleConnectionChange,
      reconnectInterval: autoReconnect ? 1000 : undefined,
      maxReconnectInterval: autoReconnect ? 8000 : undefined,
    });

    wsRef.current = ws;
    activeConnection = ws;
    connectionRefCount = 1;

    return () => {
      // Cleanup on unmount or when recording stops
      connectionRefCount--;
      if (connectionRefCount <= 0) {
        ws.disconnect();
        activeConnection = null;
        connectionRefCount = 0;
      }
      wsRef.current = null;
    };
  }, [recordingState.isRecording, url, autoReconnect]);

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
