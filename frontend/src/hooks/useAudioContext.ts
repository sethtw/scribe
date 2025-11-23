/**
 * Hook to manage singleton AudioContext instance
 */

import { useEffect, useState } from 'react';

type ContextState = 'uninitialized' | 'running' | 'suspended' | 'closed';

interface AudioContextState {
  audioContext: AudioContext | null;
  state: ContextState;
}

let globalAudioContext: AudioContext | null = null;

export function useAudioContext() {
  const [contextState, setContextState] = useState<AudioContextState>({
    audioContext: globalAudioContext,
    state: globalAudioContext ? (globalAudioContext.state as ContextState) : 'uninitialized',
  });

  useEffect(() => {
    // Resume AudioContext on user interaction if suspended
    const handleVisibilityChange = () => {
      if (
        globalAudioContext &&
        globalAudioContext.state === 'suspended' &&
        !document.hidden
      ) {
        globalAudioContext.resume();
      }
    };

    document.addEventListener('visibilitychange', handleVisibilityChange);

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange);
    };
  }, []);

  const initializeContext = () => {
    if (!globalAudioContext) {
      globalAudioContext = new AudioContext();
      setContextState({
        audioContext: globalAudioContext,
        state: globalAudioContext.state as ContextState,
      });
    }
  };

  return {
    ...contextState,
    initializeContext,
  };
}
