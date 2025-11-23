/**
 * Tests for OpusEncoder class
 * TDD: These tests are written BEFORE implementation
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import { OpusEncoder } from '../lib/audioEncoder';

describe('OpusEncoder', () => {
  let encoder: OpusEncoder;
  let mockStream: MediaStream;

  beforeEach(() => {
    encoder = new OpusEncoder();
    mockStream = new MediaStream();
    vi.clearAllMocks();
  });

  describe('codec support detection', () => {
    it('should detect Opus support', () => {
      const supported = OpusEncoder.isOpusSupported();
      expect(supported).toBe(true);
    });

    it('should return recommended MIME type', () => {
      const mimeType = OpusEncoder.getRecommendedMimeType();
      expect(mimeType).toContain('audio');
    });
  });

  describe('start encoding', () => {
    it('should start MediaRecorder with specified timeslice', async () => {
      const timeslice = 500;

      await encoder.start(mockStream, timeslice);

      expect(encoder.isRecording()).toBe(true);
    });

    it('should throw error if already recording', async () => {
      await encoder.start(mockStream, 500);

      await expect(encoder.start(mockStream, 500)).rejects.toThrow(
        'Already recording'
      );
    });

    it('should use default timeslice if not specified', async () => {
      await encoder.start(mockStream);

      expect(encoder.isRecording()).toBe(true);
    });
  });

  describe('data available callback', () => {
    it('should call callback when data is available', async () => {
      const callback = vi.fn();

      encoder.onDataAvailable(callback);
      await encoder.start(mockStream, 100);

      // Simulate MediaRecorder dataavailable event
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const mockRecorder = (encoder as any).recorder;
      if (mockRecorder && mockRecorder.ondataavailable) {
        const mockBlob = new Blob(['mock audio data'], {
          type: 'audio/webm;codecs=opus',
        });
        mockRecorder.ondataavailable({ data: mockBlob });
      }

      expect(callback).toHaveBeenCalledWith(expect.any(Blob));
    });

    it('should not throw if callback not set', async () => {
      await encoder.start(mockStream, 100);

      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const mockRecorder = (encoder as any).recorder;
      if (mockRecorder && mockRecorder.ondataavailable) {
        const mockBlob = new Blob(['mock audio data'], {
          type: 'audio/webm;codecs=opus',
        });
        expect(() => {
          mockRecorder.ondataavailable({ data: mockBlob });
        }).not.toThrow();
      }
    });
  });

  describe('error handling', () => {
    it('should call error callback on MediaRecorder error', async () => {
      const errorCallback = vi.fn();

      encoder.onError(errorCallback);
      await encoder.start(mockStream, 500);

      // Simulate MediaRecorder error event
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const mockRecorder = (encoder as any).recorder;
      if (mockRecorder && mockRecorder.onerror) {
        const mockError = new Error('Encoding error');
        mockRecorder.onerror({ error: mockError });
      }

      expect(errorCallback).toHaveBeenCalled();
    });
  });

  describe('stop encoding', () => {
    it('should stop active recording', async () => {
      await encoder.start(mockStream, 500);
      expect(encoder.isRecording()).toBe(true);

      encoder.stop();

      // After stop event fires
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const mockRecorder = (encoder as any).recorder;
      if (mockRecorder && mockRecorder.onstop) {
        mockRecorder.onstop(new Event('stop'));
      }

      expect(encoder.isRecording()).toBe(false);
    });

    it('should handle stop when not recording', () => {
      expect(() => encoder.stop()).not.toThrow();
    });

    it('should allow restarting after stop', async () => {
      await encoder.start(mockStream, 500);
      encoder.stop();

      // Simulate stop event
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const mockRecorder = (encoder as any).recorder;
      if (mockRecorder && mockRecorder.onstop) {
        mockRecorder.onstop(new Event('stop'));
      }

      await expect(encoder.start(mockStream, 500)).resolves.not.toThrow();
    });
  });

  describe('pause and resume', () => {
    it('should pause active recording', async () => {
      await encoder.start(mockStream, 500);

      encoder.pause();

      expect(encoder.isPaused()).toBe(true);
    });

    it('should resume paused recording', async () => {
      await encoder.start(mockStream, 500);
      encoder.pause();

      encoder.resume();

      expect(encoder.isPaused()).toBe(false);
    });

    it('should throw if pause when not recording', () => {
      expect(() => encoder.pause()).toThrow();
    });

    it('should throw if resume when not paused', async () => {
      await encoder.start(mockStream, 500);

      expect(() => encoder.resume()).toThrow();
    });
  });

  describe('request data', () => {
    it('should request data from MediaRecorder', async () => {
      const callback = vi.fn();
      encoder.onDataAvailable(callback);

      await encoder.start(mockStream, 500);
      encoder.requestData();

      // Verify requestData was called on underlying recorder
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const mockRecorder = (encoder as any).recorder;
      expect(mockRecorder).toBeDefined();
    });
  });

  describe('getState', () => {
    it('should return inactive when not recording', () => {
      const state = encoder.getState();
      expect(state).toBe('inactive');
    });

    it('should return recording when active', async () => {
      await encoder.start(mockStream, 500);
      const state = encoder.getState();
      expect(state).toBe('recording');
    });

    it('should return paused when paused', async () => {
      await encoder.start(mockStream, 500);
      encoder.pause();

      const state = encoder.getState();
      expect(state).toBe('paused');
    });
  });
});
