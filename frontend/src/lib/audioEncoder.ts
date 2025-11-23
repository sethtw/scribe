/**
 * OpusEncoder - Wraps MediaRecorder for Opus-encoded WebM audio
 */

import { CHUNK_SIZE_MS } from '../config/audio';

type RecordingState = 'inactive' | 'recording' | 'paused';

export class OpusEncoder {
  private recorder: MediaRecorder | null = null;
  private dataCallback: ((chunk: Blob) => void) | null = null;
  private errorCallback: ((error: Error) => void) | null = null;

  /**
   * Check if Opus encoding is supported
   */
  static isOpusSupported(): boolean {
    const mimeTypes = [
      'audio/webm;codecs=opus',
      'audio/webm',
      'audio/ogg;codecs=opus',
    ];

    return mimeTypes.some((type) => MediaRecorder.isTypeSupported(type));
  }

  /**
   * Get recommended MIME type for this browser
   */
  static getRecommendedMimeType(): string {
    const preferredTypes = [
      'audio/webm;codecs=opus',
      'audio/webm',
      'audio/ogg;codecs=opus',
    ];

    for (const type of preferredTypes) {
      if (MediaRecorder.isTypeSupported(type)) {
        return type;
      }
    }

    // Fallback to any audio type
    return 'audio/webm';
  }

  /**
   * Start encoding audio stream
   */
  async start(stream: MediaStream, timeslice: number = CHUNK_SIZE_MS): Promise<void> {
    if (this.recorder && this.recorder.state !== 'inactive') {
      throw new Error('Already recording');
    }

    const mimeType = OpusEncoder.getRecommendedMimeType();

    this.recorder = new MediaRecorder(stream, {
      mimeType,
      audioBitsPerSecond: 64000, // 64 kbps for voice + music
    });

    // Setup event handlers
    this.recorder.ondataavailable = (event: BlobEvent) => {
      if (event.data && event.data.size > 0) {
        this.dataCallback?.(event.data);
      }
    };

    this.recorder.onerror = (event: Event) => {
      const errorEvent = event as ErrorEvent;
      const error = errorEvent.error || new Error('MediaRecorder error');
      this.errorCallback?.(error);
    };

    this.recorder.onstop = () => {
      // Cleanup on stop
    };

    this.recorder.onstart = () => {
      // Recording started
    };

    // Start recording with specified timeslice
    this.recorder.start(timeslice);
  }

  /**
   * Stop encoding
   */
  stop(): void {
    if (this.recorder && this.recorder.state !== 'inactive') {
      this.recorder.stop();
    }
  }

  /**
   * Pause encoding
   */
  pause(): void {
    if (!this.recorder || this.recorder.state !== 'recording') {
      throw new Error('Cannot pause: not recording');
    }

    this.recorder.pause();
  }

  /**
   * Resume encoding after pause
   */
  resume(): void {
    if (!this.recorder || this.recorder.state !== 'paused') {
      throw new Error('Cannot resume: not paused');
    }

    this.recorder.resume();
  }

  /**
   * Request immediate data chunk
   */
  requestData(): void {
    if (this.recorder && this.recorder.state === 'recording') {
      this.recorder.requestData();
    }
  }

  /**
   * Register callback for data chunks
   */
  onDataAvailable(callback: (chunk: Blob) => void): void {
    this.dataCallback = callback;
  }

  /**
   * Register callback for errors
   */
  onError(callback: (error: Error) => void): void {
    this.errorCallback = callback;
  }

  /**
   * Check if currently recording
   */
  isRecording(): boolean {
    return this.recorder?.state === 'recording';
  }

  /**
   * Check if currently paused
   */
  isPaused(): boolean {
    return this.recorder?.state === 'paused';
  }

  /**
   * Get current recording state
   */
  getState(): RecordingState {
    return (this.recorder?.state as RecordingState) || 'inactive';
  }
}
