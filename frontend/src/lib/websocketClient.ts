/**
 * WebSocket client for real-time transcription.
 *
 * Handles bidirectional communication with backend:
 * - Sends audio chunks (base64-encoded)
 * - Receives transcript segments, speaker updates, status messages
 * - Automatic reconnection with exponential backoff
 * - Audio queueing during disconnection
 */

export interface TranscriptSegment {
  type: 'transcript_segment';
  text: string;
  speaker_id: string;
  start_time: number;
  end_time: number;
  confidence: number;
  is_final: boolean;
}

export interface SpeakerUpdate {
  type: 'speaker_update';
  speaker_id: string;
  name: string;
}

export interface StatusUpdate {
  type: 'status_update';
  status: string;
  message: string;
}

export interface ConfigurationAck {
  type: 'configuration_ack';
  success: boolean;
  message: string;
  config: Record<string, unknown>;
}

export interface TelemetryUpdateMsg {
  type: 'telemetry_update';
  timestamp: number;
  summary: Record<string, unknown>;
  recent_stages: Record<string, unknown>[][];
}

export interface TranscriptionWebSocketOptions {
  /** Called when transcript segment received */
  onTranscript?: (segment: TranscriptSegment) => void;
  /** Called when speaker update received */
  onSpeakerUpdate?: (update: SpeakerUpdate) => void;
  /** Called when status update received (non-error) */
  onStatus?: (update: StatusUpdate) => void;
  /** Called when configuration acknowledgment received */
  onConfigurationAck?: (ack: ConfigurationAck) => void;
  /** Called when telemetry update received */
  onTelemetry?: (update: TelemetryUpdateMsg) => void;
  /** Called when error occurs */
  onError?: (message: string) => void;
  /** Called when connection state changes */
  onConnectionChange?: (connected: boolean) => void;
  /** Reconnection interval in ms (default: 1000) */
  reconnectInterval?: number;
  /** Maximum reconnection interval in ms (default: 8000) */
  maxReconnectInterval?: number;
  /** Maximum audio queue size (default: 100 chunks) */
  maxQueueSize?: number;
}

export class TranscriptionWebSocket {
  private url: string;
  private ws: WebSocket | null = null;
  private sequenceNumber: number = 0;
  private audioQueue: Uint8Array[] = [];
  private reconnectDelay: number;
  private readonly reconnectInterval: number;
  private readonly maxReconnectInterval: number;
  private readonly maxQueueSize: number;
  private reconnectAttempts: number = 0;
  private shouldReconnect: boolean = true;
  private reconnectTimeout: number | null = null;

  // Event handlers
  private onTranscript?: (segment: TranscriptSegment) => void;
  private onSpeakerUpdate?: (update: SpeakerUpdate) => void;
  private onStatus?: (update: StatusUpdate) => void;
  private onConfigurationAck?: (ack: ConfigurationAck) => void;
  private onTelemetry?: (update: TelemetryUpdateMsg) => void;
  private onError?: (message: string) => void;
  private onConnectionChange?: (connected: boolean) => void;

  constructor(url: string, options: TranscriptionWebSocketOptions = {}) {
    this.url = url;

    // Options
    this.onTranscript = options.onTranscript;
    this.onSpeakerUpdate = options.onSpeakerUpdate;
    this.onStatus = options.onStatus;
    this.onConfigurationAck = options.onConfigurationAck;
    this.onTelemetry = options.onTelemetry;
    this.onError = options.onError;
    this.onConnectionChange = options.onConnectionChange;

    this.reconnectInterval = options.reconnectInterval ?? 1000;
    this.maxReconnectInterval = options.maxReconnectInterval ?? 8000;
    this.maxQueueSize = options.maxQueueSize ?? 100;

    this.reconnectDelay = this.reconnectInterval;

    // Auto-connect on instantiation
    this.connect();
  }

  /**
   * Connect to WebSocket server.
   */
  connect(): void {
    // Prevent duplicate connections - check both OPEN and CONNECTING states
    if (this.ws) {
      if (this.ws.readyState === WebSocket.OPEN) {
        console.warn('WebSocket already connected');
        return;
      }
      if (this.ws.readyState === WebSocket.CONNECTING) {
        console.warn('WebSocket connection already in progress');
        return;
      }
    }

    this.shouldReconnect = true;

    try {
      this.ws = new WebSocket(this.url);

      this.ws.onopen = this.handleOpen.bind(this);
      this.ws.onclose = this.handleClose.bind(this);
      this.ws.onerror = this.handleError.bind(this);
      this.ws.onmessage = this.handleMessage.bind(this);

      console.log('Connecting to WebSocket:', this.url);
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      this.onError?.(`Connection failed: ${error}`);
      this.scheduleReconnect();
    }
  }

  /**
   * Disconnect from WebSocket server (no reconnection).
   */
  disconnect(): void {
    this.shouldReconnect = false;

    // Cancel pending reconnection
    if (this.reconnectTimeout !== null) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }

    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }

    this.onConnectionChange?.(false);
  }

  /**
   * Check if WebSocket is connected.
   */
  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN;
  }

  /**
   * Check if WebSocket is connecting (CONNECTING state).
   * Used to prevent duplicate connection attempts during React StrictMode.
   */
  isConnecting(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.CONNECTING;
  }

  /**
   * Check if WebSocket is active (either connected or connecting).
   * Used to prevent duplicate connection attempts.
   */
  isActive(): boolean {
    return this.isConnected() || this.isConnecting();
  }

  /**
   * Send audio chunk to server.
   *
   * Audio is base64-encoded and sent as AudioChunk message.
   * If disconnected, audio is queued for sending upon reconnection.
   *
   * @param audioData - Audio samples (Uint8Array)
   */
  sendAudio(audioData: Uint8Array): void {
    // If not connected, queue audio
    if (!this.isConnected()) {
      this.queueAudio(audioData);
      return;
    }

    // Convert to base64
    const base64Audio = this.arrayBufferToBase64(audioData);

    // Create AudioChunk message
    const message = {
      type: 'audio_chunk',
      sequence: this.sequenceNumber++,
      timestamp: Date.now() / 1000, // Epoch seconds
      audio_data: base64Audio,
    };

    // Send to server
    try {
      this.ws!.send(JSON.stringify(message));
    } catch (error) {
      console.error('Failed to send audio chunk:', error);
      this.queueAudio(audioData); // Queue for retry
    }
  }

  /**
   * Send pipeline configuration to server.
   *
   * @param config - Configuration key-value pairs
   * @param applyImmediately - Whether to apply config immediately (default: true)
   */
  sendConfiguration(config: Record<string, unknown>, applyImmediately: boolean = true): void {
    if (!this.isConnected()) {
      console.warn('Cannot send configuration: not connected');
      return;
    }

    const message = {
      type: 'configuration',
      config,
      apply_immediately: applyImmediately,
    };

    try {
      this.ws!.send(JSON.stringify(message));
      console.log('Sent pipeline configuration:', config);
    } catch (error) {
      console.error('Failed to send configuration:', error);
      this.onError?.(`Failed to send configuration: ${error}`);
    }
  }

  /**
   * Queue audio chunk for sending when connection is restored.
   */
  private queueAudio(audioData: Uint8Array): void {
    // Enforce max queue size (drop oldest)
    if (this.audioQueue.length >= this.maxQueueSize) {
      this.audioQueue.shift(); // Remove oldest
      console.warn('Audio queue full, dropped oldest chunk');
    }

    this.audioQueue.push(audioData);
  }

  /**
   * Flush queued audio chunks to server.
   */
  private flushQueue(): void {
    while (this.audioQueue.length > 0 && this.isConnected()) {
      const audioData = this.audioQueue.shift()!;
      this.sendAudio(audioData);
    }

    if (this.audioQueue.length > 0) {
      console.warn(`${this.audioQueue.length} audio chunks remain queued`);
    }
  }

  /**
   * Convert Uint8Array to base64 string.
   */
  private arrayBufferToBase64(buffer: Uint8Array): string {
    let binary = '';
    const bytes = new Uint8Array(buffer);
    for (let i = 0; i < bytes.byteLength; i++) {
      binary += String.fromCharCode(bytes[i]);
    }
    return btoa(binary);
  }

  /**
   * Handle WebSocket open event.
   */
  private handleOpen(): void {
    console.log('WebSocket connected');

    // Reset reconnection state
    this.reconnectAttempts = 0;
    this.reconnectDelay = this.reconnectInterval;

    // Notify connection change
    this.onConnectionChange?.(true);

    // Flush queued audio
    if (this.audioQueue.length > 0) {
      console.log(`Flushing ${this.audioQueue.length} queued audio chunks`);
      this.flushQueue();
    }
  }

  /**
   * Handle WebSocket close event.
   */
  private handleClose(event: CloseEvent): void {
    console.log('WebSocket closed:', event.code, event.reason);

    this.onConnectionChange?.(false);

    // Reconnect if not manually disconnected
    if (this.shouldReconnect) {
      this.scheduleReconnect();
    }
  }

  /**
   * Handle WebSocket error event.
   */
  private handleError(event: Event): void {
    console.error('WebSocket error:', event);
    this.onError?.('WebSocket connection error');
  }

  /**
   * Handle WebSocket message event.
   */
  private handleMessage(event: MessageEvent): void {
    try {
      const message = JSON.parse(event.data);

      switch (message.type) {
        case 'transcript_segment':
          this.onTranscript?.(message as TranscriptSegment);
          break;

        case 'speaker_update':
          this.onSpeakerUpdate?.(message as SpeakerUpdate);
          break;

        case 'status_update':
          if (message.status === 'error') {
            this.onError?.(message.message);
          } else {
            this.onStatus?.(message as StatusUpdate);
          }
          break;

        case 'configuration_ack':
          this.onConfigurationAck?.(message as ConfigurationAck);
          break;

        case 'telemetry_update':
          this.onTelemetry?.(message as TelemetryUpdateMsg);
          break;

        default:
          console.warn('Unknown message type:', message.type);
      }
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error);
      this.onError?.('Failed to parse server message');
    }
  }

  /**
   * Schedule reconnection attempt with exponential backoff.
   */
  private scheduleReconnect(): void {
    if (!this.shouldReconnect) {
      return;
    }

    console.log(`Reconnecting in ${this.reconnectDelay}ms (attempt ${this.reconnectAttempts + 1})`);

    this.reconnectTimeout = window.setTimeout(() => {
      this.reconnectAttempts++;
      this.connect();

      // Exponential backoff (double delay each time, up to max)
      this.reconnectDelay = Math.min(
        this.reconnectDelay * 2,
        this.maxReconnectInterval
      );
    }, this.reconnectDelay);
  }
}
