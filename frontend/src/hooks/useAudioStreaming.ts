/**
 * Hook to connect audio capture with WebSocket streaming
 * Extracts raw PCM from Web Audio API and sends to backend
 */

import { useEffect, useRef } from 'react';
import { useAudioStore } from '../store/audioStore';
import { useWebSocket } from './useWebSocket';
import { useAudioCapture } from './useAudioCapture';

const CHUNK_INTERVAL_MS = 500; // Send 500ms chunks
const SAMPLE_RATE = 16000; // Backend expects 16kHz
const BUFFER_SIZE = 8192; // ScriptProcessorNode buffer size

export function useAudioStreaming() {
  const { recordingState, captureReady } = useAudioStore();
  const { sendAudio, isConnected } = useWebSocket();
  const { getMixedStream } = useAudioCapture();
  const processorRef = useRef<ScriptProcessorNode | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);
  const sourceRef = useRef<MediaStreamAudioSourceNode | null>(null);
  const bufferRef = useRef<Float32Array>(new Float32Array(0));
  const lastSendTimeRef = useRef<number>(Date.now());
  const isCleaningUpRef = useRef<boolean>(false);

  useEffect(() => {
    isCleaningUpRef.current = false;

    if (!recordingState.isRecording) {
      // Cleanup
      isCleaningUpRef.current = true;
      if (processorRef.current) {
        processorRef.current.disconnect();
        processorRef.current = null;
      }
      if (sourceRef.current) {
        sourceRef.current.disconnect();
        sourceRef.current = null;
      }
      if (audioContextRef.current) {
        audioContextRef.current = null;
      }
      return;
    }

    // Poll for audio capture to be ready (check every 500ms for up to 10 seconds)
    let pollAttempts = 0;
    const maxPollAttempts = 20; // 20 * 500ms = 10 seconds max

    const setupAudioStreaming = () => {
      // Stop if we're cleaning up
      if (isCleaningUpRef.current) {
        return;
      }

      try {
        // Verify capture is actually ready before proceeding
        const { captureReady } = useAudioStore.getState();
        if (!captureReady) {
          pollAttempts++;
          if (pollAttempts < maxPollAttempts && !isCleaningUpRef.current) {
            console.log(`Waiting for audio capture to be ready (attempt ${pollAttempts}/${maxPollAttempts})...`);
            setTimeout(setupAudioStreaming, 500);
          } else if (!isCleaningUpRef.current) {
            console.error('Audio capture not ready after 10 seconds, giving up');
          }
          return;
        }

        console.log('Audio capture is ready, initializing streaming...');

        // Get the audio context from the capture instance (don't create a new one!)
        const { captureInstance } = useAudioStore.getState();
        if (!captureInstance) {
          console.error('Capture instance disappeared, aborting');
          return;
        }

        const audioContext = captureInstance.getAudioContext();
        if (!audioContext) {
          console.error('AudioContext not available from capture instance');
          return;
        }

        audioContextRef.current = audioContext;

        // Get the mixed audio stream from DualSourceAudioCapture
        const mixedStream = getMixedStream();

        // Create source from mixed stream
        const source = audioContext.createMediaStreamSource(mixedStream);
        sourceRef.current = source;

        // Create ScriptProcessorNode to get raw PCM
        // Note: The method is called createScriptProcessor (not createScriptProcessorNode)
        const processor = audioContext.createScriptProcessor(
          BUFFER_SIZE,
          1, // mono
          1
        );
        processorRef.current = processor;

        // Process audio samples
        processor.onaudioprocess = (event) => {
          if (!isConnected()) return;

          const inputData = event.inputBuffer.getChannelData(0);

          // Accumulate audio data
          const newBuffer = new Float32Array(bufferRef.current.length + inputData.length);
          newBuffer.set(bufferRef.current);
          newBuffer.set(inputData, bufferRef.current.length);
          bufferRef.current = newBuffer;

          // Send chunk every CHUNK_INTERVAL_MS
          const now = Date.now();
          if (now - lastSendTimeRef.current >= CHUNK_INTERVAL_MS) {
            const samplesToSend = Math.floor((CHUNK_INTERVAL_MS / 1000) * SAMPLE_RATE);

            if (bufferRef.current.length >= samplesToSend) {
              // Extract chunk
              const chunk = bufferRef.current.slice(0, samplesToSend);
              bufferRef.current = bufferRef.current.slice(samplesToSend);

              // Convert float32 to int16
              const int16Data = new Int16Array(chunk.length);
              for (let i = 0; i < chunk.length; i++) {
                const s = Math.max(-1, Math.min(1, chunk[i]));
                int16Data[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
              }

              // Send as Uint8Array
              const uint8Data = new Uint8Array(int16Data.buffer);
              sendAudio(uint8Data);

              lastSendTimeRef.current = now;
              console.log(`Sent ${samplesToSend} samples (${CHUNK_INTERVAL_MS}ms)`);
            }
          }
        };

        // Connect: source → processor → destination
        source.connect(processor);
        processor.connect(audioContext.destination);

        console.log('Audio streaming initialized with mixed stream');
      } catch (error) {
        console.error('Failed to setup audio streaming:', error);
      }
    };

    // Start polling after a brief initial delay to let startCapture() begin
    const initialTimeout = setTimeout(setupAudioStreaming, 500);

    return () => {
      // Signal cleanup to stop any pending polling
      isCleaningUpRef.current = true;

      clearTimeout(initialTimeout);
      if (processorRef.current) {
        processorRef.current.disconnect();
        processorRef.current = null;
      }
      if (sourceRef.current) {
        sourceRef.current.disconnect();
        sourceRef.current = null;
      }
      // Don't close the AudioContext - it belongs to DualSourceAudioCapture
      audioContextRef.current = null;
      bufferRef.current = new Float32Array(0);
    };
  }, [recordingState.isRecording, captureReady, getMixedStream, sendAudio, isConnected]);

  return null; // This is a side-effect hook
}
