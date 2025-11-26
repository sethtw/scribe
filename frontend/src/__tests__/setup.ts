import '@testing-library/jest-dom';
import { vi } from 'vitest';

// Mock MediaStream
global.MediaStream = class MockMediaStream {
  id = 'mock-stream-id';
  active = true;
  private tracks: MediaStreamTrack[] = [];

  getAudioTracks() {
    return this.tracks;
  }

  getVideoTracks() {
    return [];
  }

  getTracks() {
    return this.tracks;
  }

  addTrack(track: MediaStreamTrack) {
    this.tracks.push(track);
  }

  removeTrack(track: MediaStreamTrack) {
    this.tracks = this.tracks.filter((t) => t !== track);
  }

  clone() {
    return new MockMediaStream();
  }

  getTrackById(id: string) {
    return this.tracks.find((t) => t.id === id);
  }
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
} as any;

// Mock Web Audio API for tests
global.AudioContext = class MockAudioContext {
  createGain() {
    const node = {
      connect: vi.fn().mockReturnThis(),
      disconnect: vi.fn(),
      gain: { value: 1 },
    };
    // Make connect return the next node in the chain
    node.connect = vi.fn().mockImplementation(function(destination) {
      return destination;
    });
    return node;
  }
  createMediaStreamDestination() {
    const mockStream = new MediaStream();
    // Add a mock audio track
    const mockTrack = {
      id: 'mock-track-id',
      kind: 'audio',
      enabled: true,
      readyState: 'live',
      stop: vi.fn(),
    };
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (mockStream as any).tracks = [mockTrack];
    mockStream.getAudioTracks = vi.fn().mockReturnValue([mockTrack]);

    return {
      stream: mockStream,
      connect: vi.fn().mockReturnThis(),
      disconnect: vi.fn(),
    };
  }
  createAnalyser() {
    const node = {
      connect: vi.fn().mockReturnThis(),
      disconnect: vi.fn(),
      fftSize: 2048,
      getByteTimeDomainData: vi.fn((array: Uint8Array) => {
        // Fill with mock audio data (sine wave around 128)
        for (let i = 0; i < array.length; i++) {
          array[i] = 128 + Math.sin(i / 10) * 20;
        }
      }),
    };
    node.connect = vi.fn().mockImplementation(function(destination) {
      return destination;
    });
    return node;
  }
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  createMediaStreamSource(_stream: MediaStream) {
    const node = {
      connect: vi.fn().mockReturnThis(),
      disconnect: vi.fn(),
    };
    node.connect = vi.fn().mockImplementation(function(destination) {
      return destination;
    });
    return node;
  }
  close() {
    return Promise.resolve();
  }
  state = 'running';
  sampleRate = 48000;
  resume = vi.fn().mockResolvedValue(undefined);
  suspend = vi.fn().mockResolvedValue(undefined);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
} as any;

// Helper to create a MediaStream with audio tracks (for system audio tests)
function createMockMediaStreamWithAudioTrack(): MediaStream {
  const stream = new MediaStream();
  const mockAudioTrack = {
    id: 'mock-audio-track',
    kind: 'audio',
    enabled: true,
    readyState: 'live',
    stop: vi.fn(),
  };
  // Add the track to internal array
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  (stream as any).tracks = [mockAudioTrack];
  // Override getAudioTracks to return the mock track
  stream.getAudioTracks = vi.fn().mockReturnValue([mockAudioTrack]);
  stream.getTracks = vi.fn().mockReturnValue([mockAudioTrack]);
  return stream;
}

// Mock getUserMedia and getDisplayMedia
global.navigator.mediaDevices = {
  getUserMedia: vi.fn().mockImplementation(() => Promise.resolve(new MediaStream())),
  getDisplayMedia: vi.fn().mockImplementation(() => Promise.resolve(createMockMediaStreamWithAudioTrack())),
  enumerateDevices: vi.fn().mockResolvedValue([]),
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
} as any;

// Mock MediaRecorder
global.MediaRecorder = class MockMediaRecorder extends EventTarget {
  static isTypeSupported = vi.fn().mockReturnValue(true);

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  ondataavailable: ((event: any) => void) | null = null;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  onerror: ((event: any) => void) | null = null;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  onstart: ((event: any) => void) | null = null;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  onstop: ((event: any) => void) | null = null;

  state: 'inactive' | 'recording' | 'paused' = 'inactive';

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  constructor(public stream: MediaStream, public options?: any) {
    super();
  }

  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  start(_timeslice?: number) {
    this.state = 'recording';
    if (this.onstart) this.onstart(new Event('start'));
  }

  stop() {
    this.state = 'inactive';
    if (this.onstop) this.onstop(new Event('stop'));
  }

  pause() {
    this.state = 'paused';
  }

  resume() {
    this.state = 'recording';
  }

  requestData() {}
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
} as any;
