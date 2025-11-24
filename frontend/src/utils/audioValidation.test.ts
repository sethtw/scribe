/**
 * Audio Validation Utility Tests
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import {
  validateBrowserSupport,
  checkAudioDevices,
  getRecommendedConfig,
} from './audioValidation';

describe('audioValidation', () => {
  describe('validateBrowserSupport', () => {
    beforeEach(() => {
      // Reset navigator mock before each test
      vi.stubGlobal('navigator', {
        userAgent: '',
        mediaDevices: {
          getDisplayMedia: vi.fn(),
          getUserMedia: vi.fn(),
        },
      });
    });

    it('should detect Chrome as supported', () => {
      vi.stubGlobal('navigator', {
        userAgent:
          'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        mediaDevices: {
          getDisplayMedia: vi.fn(),
          getUserMedia: vi.fn(),
        },
      });

      const result = validateBrowserSupport();
      expect(result.supported).toBe(true);
      expect(result.message).toContain('supported');
    });

    it('should detect Edge as supported', () => {
      vi.stubGlobal('navigator', {
        userAgent:
          'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
        mediaDevices: {
          getDisplayMedia: vi.fn(),
          getUserMedia: vi.fn(),
        },
      });

      const result = validateBrowserSupport();
      expect(result.supported).toBe(true);
    });

    it('should detect Firefox as unsupported for system audio', () => {
      vi.stubGlobal('navigator', {
        userAgent:
          'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
        mediaDevices: {
          getDisplayMedia: vi.fn(),
          getUserMedia: vi.fn(),
        },
      });

      const result = validateBrowserSupport();
      expect(result.supported).toBe(false);
      expect(result.message).toContain('Firefox');
    });

    it('should check for getDisplayMedia availability', () => {
      vi.stubGlobal('navigator', {
        userAgent: 'Chrome',
        mediaDevices: {},
      });

      const result = validateBrowserSupport();
      expect(result.supported).toBe(false);
      expect(result.message).toContain('display media');
    });

    it('should return warning for unknown browsers', () => {
      vi.stubGlobal('navigator', {
        userAgent: 'UnknownBrowser/1.0',
        mediaDevices: {
          getDisplayMedia: vi.fn(),
          getUserMedia: vi.fn(),
        },
      });

      const result = validateBrowserSupport();
      // Unknown browsers get a warning but might work
      expect(result.message).toBeTruthy();
    });
  });

  describe('checkAudioDevices', () => {
    it('should detect available microphone', async () => {
      const mockEnumerateDevices = vi.fn().mockResolvedValue([
        { kind: 'audioinput', deviceId: 'mic1', label: 'Microphone' },
        { kind: 'audiooutput', deviceId: 'speaker1', label: 'Speakers' },
      ]);

      vi.stubGlobal('navigator', {
        mediaDevices: {
          enumerateDevices: mockEnumerateDevices,
        },
      });

      const result = await checkAudioDevices();
      expect(result.hasMicrophone).toBe(true);
      expect(result.hasAudioOutput).toBe(true);
    });

    it('should detect missing microphone', async () => {
      const mockEnumerateDevices = vi.fn().mockResolvedValue([
        { kind: 'audiooutput', deviceId: 'speaker1', label: 'Speakers' },
      ]);

      vi.stubGlobal('navigator', {
        mediaDevices: {
          enumerateDevices: mockEnumerateDevices,
        },
      });

      const result = await checkAudioDevices();
      expect(result.hasMicrophone).toBe(false);
      expect(result.hasAudioOutput).toBe(true);
    });

    it('should handle enumerateDevices error gracefully', async () => {
      const mockEnumerateDevices = vi
        .fn()
        .mockRejectedValue(new Error('Permission denied'));

      vi.stubGlobal('navigator', {
        mediaDevices: {
          enumerateDevices: mockEnumerateDevices,
        },
      });

      const result = await checkAudioDevices();
      expect(result.hasMicrophone).toBe(false);
      expect(result.hasAudioOutput).toBe(false);
    });

    it('should handle missing mediaDevices API', async () => {
      vi.stubGlobal('navigator', {});

      const result = await checkAudioDevices();
      expect(result.hasMicrophone).toBe(false);
      expect(result.hasAudioOutput).toBe(false);
    });
  });

  describe('getRecommendedConfig', () => {
    it('should return standard configuration', () => {
      const config = getRecommendedConfig();

      expect(config).toHaveProperty('sampleRate');
      expect(config).toHaveProperty('channelCount');
      expect(config).toHaveProperty('echoCancellation');
      expect(config).toHaveProperty('noiseSuppression');
      expect(config).toHaveProperty('autoGainControl');
    });

    it('should use 16kHz sample rate for Whisper compatibility', () => {
      const config = getRecommendedConfig();
      expect(config.sampleRate).toBe(16000);
    });

    it('should use mono (1 channel)', () => {
      const config = getRecommendedConfig();
      expect(config.channelCount).toBe(1);
    });

    it('should enable audio processing features', () => {
      const config = getRecommendedConfig();
      expect(config.echoCancellation).toBe(true);
      expect(config.noiseSuppression).toBe(true);
      expect(config.autoGainControl).toBe(true);
    });

    it('should return configuration compatible with Web Audio API', () => {
      const config = getRecommendedConfig();
      // Valid sample rates: 8000, 16000, 22050, 24000, 32000, 44100, 48000
      const validRates = [8000, 16000, 22050, 24000, 32000, 44100, 48000];
      expect(validRates).toContain(config.sampleRate);
    });
  });

  describe('Integration', () => {
    it('should provide consistent API across all functions', () => {
      const browserCheck = validateBrowserSupport();
      const config = getRecommendedConfig();

      // All should return objects
      expect(typeof browserCheck).toBe('object');
      expect(typeof config).toBe('object');

      // Browser check should have required fields
      expect(browserCheck).toHaveProperty('supported');
      expect(browserCheck).toHaveProperty('message');
      expect(typeof browserCheck.supported).toBe('boolean');
      expect(typeof browserCheck.message).toBe('string');
    });
  });
});
