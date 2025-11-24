/**
 * DualSourceAudioCapture - Captures and mixes microphone + system audio
 * Implements Web Audio API for advanced audio routing and gain staging
 */

import type {
  AudioStreamConfig,
  AudioLevels,
  GainSettings,
  PermissionStatus,
} from '../types/audio';
import { AUDIO_CONSTRAINTS, GAIN_DEFAULTS } from '../config/audio';

type PermissionType = 'microphone' | 'system' | 'both';

export class DualSourceAudioCapture {
  private audioContext: AudioContext | null = null;
  private microphoneStream: MediaStream | null = null;
  private systemAudioStream: MediaStream | null = null;
  private microphoneSource: MediaStreamAudioSourceNode | null = null;
  private systemAudioSource: MediaStreamAudioSourceNode | null = null;
  private microphoneGain: GainNode | null = null;
  private systemAudioGain: GainNode | null = null;
  private microphoneAnalyser: AnalyserNode | null = null;
  private systemAudioAnalyser: AnalyserNode | null = null;
  private destination: MediaStreamAudioDestinationNode | null = null;
  private capturing = false;

  private gainSettings: GainSettings = { ...GAIN_DEFAULTS };

  /**
   * Request permissions for audio capture
   */
  async requestPermissions(type: PermissionType): Promise<PermissionStatus> {
    const status: PermissionStatus = {
      microphone: false,
      systemAudio: false,
    };

    try {
      // Request microphone
      if (type === 'microphone' || type === 'both') {
        try {
          this.microphoneStream = await navigator.mediaDevices.getUserMedia(
            AUDIO_CONSTRAINTS.microphone
          );
          status.microphone = true;
          console.log('Microphone permission granted');
        } catch (micError) {
          console.warn('Microphone permission denied:', micError);
          // Continue - system audio might still work
        }
      }

      // Request system audio (Chrome/Edge only)
      if (type === 'system' || type === 'both') {
        try {
          // Chrome requires explicit constraints for system audio
          const displayMediaOptions: DisplayMediaStreamOptions = {
            video: {
              width: { ideal: 1 },
              height: { ideal: 1 },
              frameRate: { ideal: 1 },
            },
            audio: {
              echoCancellation: false,
              noiseSuppression: false,
              autoGainControl: false,
            } as MediaTrackConstraints,
          };

          this.systemAudioStream = await navigator.mediaDevices.getDisplayMedia(
            displayMediaOptions
          );

          // Check if audio track exists
          const audioTracks = this.systemAudioStream.getAudioTracks();
          if (audioTracks.length > 0) {
            status.systemAudio = true;
            console.log('System audio permission granted');
          } else {
            console.warn('System audio granted but no audio tracks found. User may not have checked "Share system audio"');
            this.systemAudioStream = null;
          }
        } catch (displayError) {
          console.warn('System audio permission denied or not supported:', displayError);
          // Continue - microphone might still work
        }
      }

      return status;
    } catch (error) {
      console.error('Permission request failed:', error);
      return status;
    }
  }

  /**
   * Start audio capture with specified configuration
   */
  async startCapture(config: AudioStreamConfig): Promise<void> {
    if (!this.microphoneStream && !this.systemAudioStream) {
      throw new Error(
        'No audio streams available. Request permissions first.'
      );
    }

    // Create AudioContext
    this.audioContext = new AudioContext({
      sampleRate: config.sampleRate,
    });

    // Create destination for mixed output
    this.destination = this.audioContext.createMediaStreamDestination();

    // Setup microphone if available
    if (this.microphoneStream) {
      this.microphoneSource = this.audioContext.createMediaStreamSource(
        this.microphoneStream
      );
      this.microphoneGain = this.audioContext.createGain();
      this.microphoneAnalyser = this.audioContext.createAnalyser();
      this.microphoneAnalyser.fftSize = 2048;

      // Convert dB to linear gain
      this.microphoneGain.gain.value = this.dbToLinear(
        this.gainSettings.microphone
      );

      this.microphoneSource
        .connect(this.microphoneGain)
        .connect(this.microphoneAnalyser)
        .connect(this.destination);
    }

    // Setup system audio if available
    if (this.systemAudioStream) {
      this.systemAudioSource = this.audioContext.createMediaStreamSource(
        this.systemAudioStream
      );
      this.systemAudioGain = this.audioContext.createGain();
      this.systemAudioAnalyser = this.audioContext.createAnalyser();
      this.systemAudioAnalyser.fftSize = 2048;

      // Convert dB to linear gain
      this.systemAudioGain.gain.value = this.dbToLinear(
        this.gainSettings.system
      );

      this.systemAudioSource
        .connect(this.systemAudioGain)
        .connect(this.systemAudioAnalyser)
        .connect(this.destination);
    }

    this.capturing = true;
  }

  /**
   * Stop audio capture and cleanup resources
   */
  async stopCapture(): Promise<void> {
    this.capturing = false;

    // Disconnect nodes
    this.microphoneSource?.disconnect();
    this.systemAudioSource?.disconnect();
    this.microphoneGain?.disconnect();
    this.systemAudioGain?.disconnect();
    this.microphoneAnalyser?.disconnect();
    this.systemAudioAnalyser?.disconnect();

    // Stop streams
    this.microphoneStream?.getTracks().forEach((track) => track.stop());
    this.systemAudioStream?.getTracks().forEach((track) => track.stop());

    // Close audio context
    await this.audioContext?.close();

    // Reset state
    this.audioContext = null;
    this.microphoneStream = null;
    this.systemAudioStream = null;
    this.microphoneSource = null;
    this.systemAudioSource = null;
    this.microphoneGain = null;
    this.systemAudioGain = null;
    this.microphoneAnalyser = null;
    this.systemAudioAnalyser = null;
    this.destination = null;
  }

  /**
   * Check if currently capturing
   */
  isCapturing(): boolean {
    return this.capturing;
  }

  /**
   * Set gain for audio sources
   */
  setGain(settings: GainSettings): void {
    this.gainSettings = { ...settings };

    if (this.microphoneGain) {
      this.microphoneGain.gain.value = this.dbToLinear(settings.microphone);
    }

    if (this.systemAudioGain) {
      this.systemAudioGain.gain.value = this.dbToLinear(settings.system);
    }
  }

  /**
   * Get current gain settings
   */
  getGain(): GainSettings {
    return { ...this.gainSettings };
  }

  /**
   * Get current audio levels (0-1 range)
   */
  getAudioLevel(): AudioLevels {
    const levels: AudioLevels = {
      mic: 0,
      system: 0,
    };

    if (this.microphoneAnalyser) {
      levels.mic = this.getAnalyserLevel(this.microphoneAnalyser);
    }

    if (this.systemAudioAnalyser) {
      levels.system = this.getAnalyserLevel(this.systemAudioAnalyser);
    }

    return levels;
  }

  /**
   * Get mixed output stream for recording
   */
  getMixedStream(): MediaStream {
    if (!this.destination) {
      throw new Error('No active capture. Call startCapture() first.');
    }

    return this.destination.stream;
  }

  /**
   * Get AudioContext (for advanced use)
   */
  getAudioContext(): AudioContext | null {
    return this.audioContext;
  }

  /**
   * Convert decibels to linear gain
   */
  private dbToLinear(db: number): number {
    return Math.pow(10, db / 20);
  }

  /**
   * Get audio level from analyser node
   */
  private getAnalyserLevel(analyser: AnalyserNode): number {
    const dataArray = new Uint8Array(analyser.fftSize);
    analyser.getByteTimeDomainData(dataArray);

    // Calculate RMS (Root Mean Square) for level
    let sum = 0;
    for (let i = 0; i < dataArray.length; i++) {
      const normalized = (dataArray[i] - 128) / 128;
      sum += normalized * normalized;
    }

    const rms = Math.sqrt(sum / dataArray.length);
    return Math.min(1, rms * 2); // Scale to 0-1 range
  }
}
