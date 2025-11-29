/**
 * Hook to manage WebSocket connection for real-time transcription
 *
 * Integrates:
 * - Hallucination filtering (silence gate)
 * - Routing based on is_final flag
 * - React StrictMode safe (prevents duplicate connections)
 */

import { useEffect, useRef, useCallback } from 'react';
import { TranscriptionWebSocket, type TranscriptSegment, type ConfigurationAck, type TelemetryUpdateMsg } from '../lib/websocketClient';
import { useTranscriptStore } from '../store/transcriptStore';
import { useAudioStore } from '../store/audioStore';
import { usePipelineConfigStore } from '../store/pipelineConfigStore';
import { useTelemetryStore } from '../store/telemetryStore';
import { isHallucination } from '../utils/silenceGate';
import type { AlignedSegment } from '../types/transcript';
import type { PipelineConfig } from '../types/pipelineConfig';
import type { TelemetryUpdate, TelemetrySummary, StageMetrics } from '../types/telemetry';

// Use environment variable for WebSocket URL (Docker-aware)
// Fallback to localhost:8000 for local development
const DEFAULT_WS_URL = `${import.meta.env.VITE_BACKEND_URL || 'ws://localhost:8000'}/ws`;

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
  const setLastAck = usePipelineConfigStore((state) => state.setLastAck);
  const getConfigForBackend = usePipelineConfigStore((state) => state.getConfigForBackend);
  const currentConfig = usePipelineConfigStore((state) => state.config);
  const updateTelemetry = useTelemetryStore((state) => state.updateFromServer);

  // Store callbacks in refs to avoid stale closures and unnecessary effect re-runs
  const addFinalSegmentRef = useRef(addFinalSegment);
  const setInterimSegmentRef = useRef(setInterimSegment);
  const setConnectedRef = useRef(setConnected);
  const updateSpeakerNameRef = useRef(updateSpeakerName);
  const setLastAckRef = useRef(setLastAck);
  const getConfigForBackendRef = useRef(getConfigForBackend);
  const currentConfigRef = useRef(currentConfig);
  const updateTelemetryRef = useRef(updateTelemetry);

  // Keep refs updated
  addFinalSegmentRef.current = addFinalSegment;
  setInterimSegmentRef.current = setInterimSegment;
  setConnectedRef.current = setConnected;
  updateSpeakerNameRef.current = updateSpeakerName;
  setLastAckRef.current = setLastAck;
  getConfigForBackendRef.current = getConfigForBackend;
  currentConfigRef.current = currentConfig;
  updateTelemetryRef.current = updateTelemetry;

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
    // Check isActive() which includes CONNECTING state to prevent duplicate connections
    if (activeConnection && activeConnection.isActive()) {
      console.log('Reusing existing WebSocket connection (active or connecting)');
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

    // Track if we've sent initial config for this connection
    let initialConfigSent = false;

    // Connection change handler - sends pending config when connected
    const handleConnectionChange = (connected: boolean) => {
      setConnectedRef.current(connected);

      // When WebSocket connects, send the current pipeline configuration
      // This ensures backend starts with user's preferred settings
      if (connected && !initialConfigSent) {
        initialConfigSent = true;
        const configToSend = getConfigForBackendRef.current();
        // Only send if there are non-default values
        if (Object.keys(configToSend).length > 0) {
          console.log('Sending initial pipeline configuration:', configToSend);
          // Use setTimeout to ensure wsRef.current is set after constructor returns
          setTimeout(() => {
            if (wsRef.current?.isConnected()) {
              wsRef.current.sendConfiguration(configToSend as Record<string, unknown>, true);
            }
          }, 0);
        }
      }
    };

    // Configuration ack handler
    const handleConfigurationAck = (ack: ConfigurationAck) => {
      console.log('Configuration ack:', ack.success ? 'success' : 'failed', '-', ack.message);
      setLastAckRef.current({
        type: 'configuration_ack',
        success: ack.success,
        message: ack.message,
        config: ack.config as PipelineConfig,
      });
    };

    // Telemetry update handler - converts raw message to typed TelemetryUpdate
    const handleTelemetry = (msg: TelemetryUpdateMsg) => {
      // Convert the raw message to typed TelemetryUpdate
      const update: TelemetryUpdate = {
        type: 'telemetry_update',
        timestamp: msg.timestamp,
        summary: msg.summary as TelemetrySummary,
        recent_stages: msg.recent_stages as StageMetrics[][],
      };
      updateTelemetryRef.current(update);
    };

    // Create WebSocket connection
    const ws = new TranscriptionWebSocket(url, {
      onTranscript: handleTranscript,
      onSpeakerUpdate: handleSpeakerUpdate,
      onStatus: handleStatus,
      onConfigurationAck: handleConfigurationAck,
      onTelemetry: handleTelemetry,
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

  // Send pipeline configuration to server
  const sendConfiguration = useCallback((config: Partial<PipelineConfig>, applyImmediately: boolean = true) => {
    if (wsRef.current && wsRef.current.isConnected()) {
      wsRef.current.sendConfiguration(config as Record<string, unknown>, applyImmediately);
    } else {
      console.warn('Cannot send configuration: WebSocket not connected');
    }
  }, []);

  return {
    sendAudio,
    isConnected,
    sendConfiguration,
    wsRef,
  };
}
