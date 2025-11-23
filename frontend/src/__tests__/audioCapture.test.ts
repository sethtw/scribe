/**
 * Tests for DualSourceAudioCapture class
 * TDD: These tests are written BEFORE implementation
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { DualSourceAudioCapture } from '../lib/audioCapture';
import type { AudioStreamConfig, GainSettings } from '../types/audio';

describe('DualSourceAudioCapture', () => {
  let audioCapture: DualSourceAudioCapture;

  beforeEach(() => {
    audioCapture = new DualSourceAudioCapture();
    vi.clearAllMocks();
  });

  afterEach(async () => {
    await audioCapture.stopCapture();
  });

  describe('requestPermissions', () => {
    it('should request microphone permissions successfully', async () => {
      const result = await audioCapture.requestPermissions('microphone');

      expect(result.microphone).toBe(true);
      expect(navigator.mediaDevices.getUserMedia).toHaveBeenCalled();
    });

    it('should request system audio permissions successfully', async () => {
      const result = await audioCapture.requestPermissions('system');

      expect(result.systemAudio).toBe(true);
      expect(navigator.mediaDevices.getDisplayMedia).toHaveBeenCalled();
    });

    it('should request both permissions when type is "both"', async () => {
      const result = await audioCapture.requestPermissions('both');

      expect(result.microphone).toBe(true);
      expect(result.systemAudio).toBe(true);
      expect(navigator.mediaDevices.getUserMedia).toHaveBeenCalled();
      expect(navigator.mediaDevices.getDisplayMedia).toHaveBeenCalled();
    });

    it('should handle permission denial gracefully', async () => {
      vi.mocked(navigator.mediaDevices.getUserMedia).mockRejectedValueOnce(
        new Error('Permission denied')
      );

      const result = await audioCapture.requestPermissions('microphone');

      expect(result.microphone).toBe(false);
    });
  });

  describe('startCapture', () => {
    it('should start capture with microphone only', async () => {
      await audioCapture.requestPermissions('microphone');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);

      expect(audioCapture.isCapturing()).toBe(true);
    });

    it('should throw error if permissions not granted', async () => {
      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await expect(audioCapture.startCapture(config)).rejects.toThrow();
    });

    it('should create AudioContext and GainNodes', async () => {
      await audioCapture.requestPermissions('microphone');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);

      const context = audioCapture.getAudioContext();
      expect(context).toBeDefined();
      expect(context?.state).toBe('running');
    });
  });

  describe('stopCapture', () => {
    it('should stop active capture', async () => {
      await audioCapture.requestPermissions('microphone');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);
      expect(audioCapture.isCapturing()).toBe(true);

      await audioCapture.stopCapture();
      expect(audioCapture.isCapturing()).toBe(false);
    });

    it('should handle stop when not capturing', async () => {
      await expect(audioCapture.stopCapture()).resolves.not.toThrow();
    });
  });

  describe('gain control', () => {
    it('should set microphone gain', async () => {
      await audioCapture.requestPermissions('microphone');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);

      const gainSettings: GainSettings = {
        microphone: 10, // +10dB
        system: -15,
      };

      audioCapture.setGain(gainSettings);

      const currentGain = audioCapture.getGain();
      expect(currentGain.microphone).toBe(10);
    });

    it('should set system audio gain', async () => {
      await audioCapture.requestPermissions('system');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);

      const gainSettings: GainSettings = {
        microphone: 0,
        system: -20, // -20dB attenuation
      };

      audioCapture.setGain(gainSettings);

      const currentGain = audioCapture.getGain();
      expect(currentGain.system).toBe(-20);
    });
  });

  describe('audio level monitoring', () => {
    it('should return audio levels for microphone', async () => {
      await audioCapture.requestPermissions('microphone');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);

      const levels = audioCapture.getAudioLevel();
      expect(levels.mic).toBeGreaterThanOrEqual(0);
      expect(levels.mic).toBeLessThanOrEqual(1);
    });

    it('should return 0 for inactive sources', async () => {
      const levels = audioCapture.getAudioLevel();
      expect(levels.mic).toBe(0);
      expect(levels.system).toBe(0);
    });
  });

  describe('mixed stream output', () => {
    it('should provide mixed MediaStream for recording', async () => {
      await audioCapture.requestPermissions('both');

      const config: AudioStreamConfig = {
        sampleRate: 16000,
        channels: 1,
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
      };

      await audioCapture.startCapture(config);

      const stream = audioCapture.getMixedStream();
      expect(stream).toBeInstanceOf(MediaStream);
      expect(stream.getAudioTracks().length).toBeGreaterThan(0);
    });

    it('should throw error if no active capture', () => {
      expect(() => audioCapture.getMixedStream()).toThrow();
    });
  });
});
