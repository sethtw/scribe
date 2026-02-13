/**
 * Speaker enrollment modal
 *
 * Allows recording a short audio sample with a name to enroll a new speaker.
 * Reuses the browser's MediaRecorder for audio capture.
 */

import { useState, useRef, useCallback, useEffect } from 'react';

interface EnrollmentModalProps {
  isOpen: boolean;
  onClose: () => void;
  onEnroll: (name: string, audioData: Uint8Array) => void;
}

type EnrollmentState = 'idle' | 'recording' | 'processing' | 'success' | 'error';

export function EnrollmentModal({ isOpen, onClose, onEnroll }: EnrollmentModalProps) {
  const [name, setName] = useState('');
  const [state, setState] = useState<EnrollmentState>('idle');
  const [errorMessage, setErrorMessage] = useState('');
  const [audioLevel, setAudioLevel] = useState(0);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const animFrameRef = useRef<number>(0);
  const autoStopRef = useRef<number>(0);
  const streamRef = useRef<MediaStream | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);

  // Stable refs for callbacks used inside onstop closure
  const nameRef = useRef(name);
  nameRef.current = name;
  const onEnrollRef = useRef(onEnroll);
  onEnrollRef.current = onEnroll;
  const onCloseRef = useRef(onClose);
  onCloseRef.current = onClose;

  /** Clean up all recording resources */
  const cleanup = useCallback(() => {
    if (animFrameRef.current) {
      cancelAnimationFrame(animFrameRef.current);
      animFrameRef.current = 0;
    }
    if (autoStopRef.current) {
      clearTimeout(autoStopRef.current);
      autoStopRef.current = 0;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
    setAudioLevel(0);
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      cleanup();
      mediaRecorderRef.current = null;
    };
  }, [cleanup]);

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { sampleRate: 16000, channelCount: 1, echoCancellation: true },
      });
      streamRef.current = stream;

      // Set up audio level monitoring
      const audioCtx = new AudioContext();
      audioCtxRef.current = audioCtx;
      const source = audioCtx.createMediaStreamSource(stream);
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);

      const dataArray = new Uint8Array(analyser.frequencyBinCount);
      const updateLevel = () => {
        if (!streamRef.current) return; // Stopped
        analyser.getByteTimeDomainData(dataArray);
        let sum = 0;
        for (let i = 0; i < dataArray.length; i++) {
          const v = (dataArray[i] - 128) / 128;
          sum += v * v;
        }
        setAudioLevel(Math.sqrt(sum / dataArray.length));
        animFrameRef.current = requestAnimationFrame(updateLevel);
      };
      updateLevel();

      chunksRef.current = [];
      const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm;codecs=opus' });

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      recorder.onstop = async () => {
        cleanup();
        setState('processing');

        let decodeCtx: AudioContext | null = null;
        try {
          const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
          const arrayBuffer = await blob.arrayBuffer();
          decodeCtx = new AudioContext({ sampleRate: 16000 });
          const audioBuffer = await decodeCtx.decodeAudioData(arrayBuffer);
          const pcmFloat32 = audioBuffer.getChannelData(0);

          // Send as Uint8Array view of the Float32Array buffer
          // Backend expects float32 PCM — create a proper copy of the underlying bytes
          const float32Copy = new Float32Array(pcmFloat32.length);
          float32Copy.set(pcmFloat32);
          const uint8 = new Uint8Array(float32Copy.buffer);

          onEnrollRef.current(nameRef.current, uint8);
          setState('success');

          // Auto-close after success
          setTimeout(() => {
            setState('idle');
            setName('');
            onCloseRef.current();
          }, 1500);
        } catch (err) {
          setState('error');
          setErrorMessage(`Failed to process audio: ${err}`);
        } finally {
          if (decodeCtx) {
            decodeCtx.close().catch(() => {});
          }
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start(100);
      setState('recording');

      // Auto-stop after 5 seconds
      autoStopRef.current = window.setTimeout(() => {
        if (recorder.state === 'recording') {
          recorder.stop();
        }
      }, 5000);
    } catch (err) {
      cleanup();
      setState('error');
      setErrorMessage(`Microphone access denied: ${err}`);
    }
  }, [cleanup]);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current?.state === 'recording') {
      mediaRecorderRef.current.stop();
    }
  }, []);

  const handleClose = useCallback(() => {
    if (state === 'recording') {
      // Stop recording first — onstop will fire but we reset state below
      stopRecording();
    }
    cleanup();
    setState('idle');
    setName('');
    setErrorMessage('');
    onClose();
  }, [stopRecording, cleanup, onClose, state]);

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        background: 'rgba(0,0,0,0.6)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 1000,
      }}
      onClick={state === 'recording' ? undefined : handleClose}
    >
      <div
        style={{
          background: '#1e1e1e',
          borderRadius: '8px',
          padding: '24px',
          minWidth: '340px',
          maxWidth: '400px',
          border: '1px solid #333',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <h3 style={{ margin: '0 0 16px', fontSize: '1.1em' }}>Enroll Speaker</h3>

        {/* Name input */}
        <input
          type="text"
          placeholder="Speaker name (e.g., DM, Alice)"
          value={name}
          onChange={(e) => setName(e.target.value.slice(0, 100))}
          disabled={state !== 'idle'}
          style={{
            width: '100%',
            padding: '8px 12px',
            marginBottom: '12px',
            background: '#2a2a2a',
            border: '1px solid #444',
            borderRadius: '4px',
            color: '#fff',
            fontSize: '0.9em',
            boxSizing: 'border-box',
          }}
        />

        {/* Audio level bar */}
        {state === 'recording' && (
          <div
            style={{
              height: '8px',
              background: '#333',
              borderRadius: '4px',
              marginBottom: '12px',
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                height: '100%',
                width: `${Math.min(audioLevel * 500, 100)}%`,
                background: '#4A90D9',
                transition: 'width 50ms',
                borderRadius: '4px',
              }}
            />
          </div>
        )}

        {/* Status message */}
        {state === 'recording' && (
          <p style={{ color: '#E74C3C', fontSize: '0.85em', margin: '0 0 12px' }}>
            Recording... Speak clearly for 3-5 seconds.
          </p>
        )}
        {state === 'processing' && (
          <p style={{ color: '#F39C12', fontSize: '0.85em', margin: '0 0 12px' }}>
            Processing enrollment...
          </p>
        )}
        {state === 'success' && (
          <p style={{ color: '#2ECC71', fontSize: '0.85em', margin: '0 0 12px' }}>
            Speaker enrolled successfully!
          </p>
        )}
        {state === 'error' && (
          <p style={{ color: '#E74C3C', fontSize: '0.85em', margin: '0 0 12px' }}>
            {errorMessage}
          </p>
        )}

        {/* Buttons */}
        <div style={{ display: 'flex', gap: '8px', justifyContent: 'flex-end' }}>
          <button
            onClick={handleClose}
            style={{
              padding: '8px 16px',
              background: '#333',
              border: '1px solid #555',
              borderRadius: '4px',
              color: '#ccc',
              cursor: 'pointer',
            }}
          >
            Cancel
          </button>

          {state === 'idle' && (
            <button
              onClick={startRecording}
              disabled={!name.trim()}
              style={{
                padding: '8px 16px',
                background: name.trim() ? '#E74C3C' : '#555',
                border: 'none',
                borderRadius: '4px',
                color: '#fff',
                cursor: name.trim() ? 'pointer' : 'not-allowed',
                fontWeight: 600,
              }}
            >
              Record
            </button>
          )}

          {state === 'recording' && (
            <button
              onClick={stopRecording}
              style={{
                padding: '8px 16px',
                background: '#F39C12',
                border: 'none',
                borderRadius: '4px',
                color: '#fff',
                cursor: 'pointer',
                fontWeight: 600,
              }}
            >
              Stop
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
