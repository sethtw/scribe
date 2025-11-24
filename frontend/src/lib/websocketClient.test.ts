/**
 * Tests for WebSocket client (frontend → backend communication).
 *
 * Following TDD methodology: tests written before implementation.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
/* eslint-disable @typescript-eslint/no-unused-vars */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { TranscriptionWebSocket } from './websocketClient';

// Mock WebSocket
class MockWebSocket {
  url: string;
  readyState: number = WebSocket.CONNECTING;
  onopen: ((event: Event) => void) | null = null;
  onclose: ((event: CloseEvent) => void) | null = null;
  onerror: ((event: Event) => void) | null = null;
  onmessage: ((event: MessageEvent) => void) | null = null;

  sentMessages: string[] = [];

  constructor(url: string) {
    this.url = url;
    // Simulate connection opening after a short delay
    setTimeout(() => {
      this.readyState = WebSocket.OPEN;
      if (this.onopen) {
        this.onopen(new Event('open'));
      }
    }, 10);
  }

  send(data: string): void {
    if (this.readyState !== WebSocket.OPEN) {
      throw new Error('WebSocket is not open');
    }
    this.sentMessages.push(data);
  }

  close(): void {
    this.readyState = WebSocket.CLOSED;
    if (this.onclose) {
      this.onclose(new CloseEvent('close'));
    }
  }

  // Test helper: simulate receiving a message
  simulateMessage(data: string): void {
    if (this.onmessage) {
      this.onmessage(new MessageEvent('message', { data }));
    }
  }

  // Test helper: simulate connection error
  simulateError(): void {
    if (this.onerror) {
      this.onerror(new Event('error'));
    }
  }
}

// Replace global WebSocket with mock
const originalWebSocket = global.WebSocket;
beforeEach(() => {
   
  (global as any).WebSocket = MockWebSocket;
});

afterEach(() => {
  global.WebSocket = originalWebSocket;
});


describe('TranscriptionWebSocket', () => {
  describe('Connection Management', () => {
    it('connects to WebSocket server on instantiation', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      expect(client.isConnected()).toBe(true);
    });

    it('calls onConnectionChange when connection opens', async () => {
      const onConnectionChange = vi.fn();
      const _client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onConnectionChange,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      expect(onConnectionChange).toHaveBeenCalledWith(true);
    });

    it('calls onConnectionChange when connection closes', async () => {
      const onConnectionChange = vi.fn();
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onConnectionChange,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      client.disconnect();

      expect(onConnectionChange).toHaveBeenCalledWith(false);
    });

    it('disconnects cleanly', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      client.disconnect();

      expect(client.isConnected()).toBe(false);
    });
  });

  describe('Sending Audio', () => {
    it('sends audio chunks as base64', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      const audioData = new Uint8Array([1, 2, 3, 4]);
      client.sendAudio(audioData);

       
      const ws = (client as any).ws as MockWebSocket;
      expect(ws.sentMessages.length).toBe(1);

      const message = JSON.parse(ws.sentMessages[0]);
      expect(message.type).toBe('audio_chunk');
      expect(message.sequence).toBe(0);
      expect(message.audio_data).toBeTruthy();
    });

    it('increments sequence numbers for audio chunks', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      client.sendAudio(new Uint8Array([1, 2]));
      client.sendAudio(new Uint8Array([3, 4]));
      client.sendAudio(new Uint8Array([5, 6]));

       
      const ws = (client as any).ws as MockWebSocket;

      const msg1 = JSON.parse(ws.sentMessages[0]);
      const msg2 = JSON.parse(ws.sentMessages[1]);
      const msg3 = JSON.parse(ws.sentMessages[2]);

      expect(msg1.sequence).toBe(0);
      expect(msg2.sequence).toBe(1);
      expect(msg3.sequence).toBe(2);
    });

    it('queues audio chunks when disconnected', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      client.disconnect();

      // Send audio while disconnected
      client.sendAudio(new Uint8Array([1, 2]));
      client.sendAudio(new Uint8Array([3, 4]));

      // Queue should have 2 chunks
       
      const queueSize = (client as any).audioQueue.length;
      expect(queueSize).toBe(2);
    });

    it('flushes queued audio on reconnection', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws1 = (client as any).ws as MockWebSocket;
      const initialMessageCount = ws1.sentMessages.length;

      client.disconnect();

      // Queue audio
      client.sendAudio(new Uint8Array([1, 2]));
      client.sendAudio(new Uint8Array([3, 4]));

      // Reconnect
      client.connect();

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws2 = (client as any).ws as MockWebSocket;

      // Should have sent queued messages
      expect(ws2.sentMessages.length).toBeGreaterThan(0);
    });

    it('drops oldest chunks when queue overflows', async () => {
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        maxQueueSize: 3,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      client.disconnect();

      // Queue 5 chunks (max is 3)
      for (let i = 0; i < 5; i++) {
        client.sendAudio(new Uint8Array([i]));
      }

      const queueSize = (client as any).audioQueue.length;
      expect(queueSize).toBe(3);
    });
  });

  describe('Receiving Messages', () => {
    it('calls onTranscript when transcript segment received', async () => {
      const onTranscript = vi.fn();
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onTranscript,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws = (client as any).ws as MockWebSocket;
      ws.simulateMessage(JSON.stringify({
        type: 'transcript_segment',
        text: 'The rogue rolls for stealth',
        speaker_id: 'speaker_0',
        start_time: 0.0,
        end_time: 2.5,
        confidence: 0.95,
      }));

      expect(onTranscript).toHaveBeenCalledWith({
        type: 'transcript_segment',
        text: 'The rogue rolls for stealth',
        speaker_id: 'speaker_0',
        start_time: 0.0,
        end_time: 2.5,
        confidence: 0.95,
      });
    });

    it('calls onSpeakerUpdate when speaker update received', async () => {
      const onSpeakerUpdate = vi.fn();
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onSpeakerUpdate,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws = (client as any).ws as MockWebSocket;
      ws.simulateMessage(JSON.stringify({
        type: 'speaker_update',
        speaker_id: 'speaker_0',
        name: 'Dungeon Master',
      }));

      expect(onSpeakerUpdate).toHaveBeenCalledWith({
        type: 'speaker_update',
        speaker_id: 'speaker_0',
        name: 'Dungeon Master',
      });
    });

    it('calls onStatus when status update received', async () => {
      const onStatus = vi.fn();
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onStatus,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws = (client as any).ws as MockWebSocket;
      ws.simulateMessage(JSON.stringify({
        type: 'status_update',
        status: 'processing',
        message: 'Transcribing audio...',
      }));

      expect(onStatus).toHaveBeenCalledWith({
        type: 'status_update',
        status: 'processing',
        message: 'Transcribing audio...',
      });
    });

    it('calls onError when error status received', async () => {
      const onError = vi.fn();
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onError,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws = (client as any).ws as MockWebSocket;
      ws.simulateMessage(JSON.stringify({
        type: 'status_update',
        status: 'error',
        message: 'GPU memory exhausted',
      }));

      expect(onError).toHaveBeenCalledWith('GPU memory exhausted');
    });

    it('handles malformed JSON gracefully', async () => {
      const onError = vi.fn();
      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        onError,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws = (client as any).ws as MockWebSocket;
      ws.simulateMessage('not valid json');

      // Should not crash, should call error handler
      expect(onError).toHaveBeenCalled();
    });
  });

  describe('Reconnection Logic', () => {
    it.skip('attempts reconnection after connection loss', async () => {
      vi.useFakeTimers();

      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        reconnectInterval: 1000,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      const ws = (client as any).ws as MockWebSocket;
      ws.simulateError();
      ws.close();

      // Fast-forward time to trigger reconnection
      vi.advanceTimersByTime(1100);

      await new Promise(resolve => setTimeout(resolve, 20));

      // Should have created new WebSocket
      const ws2 = (client as any).ws;
      expect(ws2).not.toBe(ws);

      vi.useRealTimers();
    });

    it.skip('uses exponential backoff for reconnection', async () => {
      vi.useFakeTimers();

      const client = new TranscriptionWebSocket('ws://localhost:8000/ws', {
        reconnectInterval: 1000,
        maxReconnectInterval: 8000,
      });

      await new Promise(resolve => setTimeout(resolve, 20));

      // Simulate multiple disconnections
      for (let i = 0; i < 3; i++) {
        const ws = (client as any).ws as MockWebSocket;
        ws.simulateError();
        ws.close();

        const reconnectDelay = (client as any).reconnectDelay;
        expect(reconnectDelay).toBe(Math.min(1000 * Math.pow(2, i), 8000));

        vi.advanceTimersByTime(reconnectDelay + 100);
        await new Promise(resolve => setTimeout(resolve, 20));
      }

      vi.useRealTimers();
    });

    it.skip('stops reconnection attempts when manually disconnected', async () => {
      vi.useFakeTimers();

      const client = new TranscriptionWebSocket('ws://localhost:8000/ws');

      await new Promise(resolve => setTimeout(resolve, 20));

      client.disconnect();

      // Fast-forward time
      vi.advanceTimersByTime(10000);

      // Should not have reconnected
      expect(client.isConnected()).toBe(false);

      vi.useRealTimers();
    });
  });
});
