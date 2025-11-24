/**
 * Session Scribe - D&D Session Transcription App
 */

import { useCallback } from 'react';
import { BrowserWarning } from './components/BrowserWarning';
import { AudioCapture } from './components/AudioCapture';
import { AudioLevelMeter } from './components/AudioLevelMeter';
import { GainControls } from './components/GainControls';
import { TranscriptViewer } from './components/TranscriptViewer';
import { useAudioStore } from './store/audioStore';
import { useAudioCapture } from './hooks/useAudioCapture';
import { useWebSocket } from './hooks/useWebSocket';
import { useAudioStreaming } from './hooks/useAudioStreaming';
import type { GainSettings } from './types/audio';
import './App.css';

function App() {
  const { audioLevels, gainSettings } = useAudioStore();
  const { setGain } = useAudioCapture();

  // Initialize WebSocket connection (auto-connects when recording starts)
  useWebSocket();

  // Connect audio capture to WebSocket (records and sends audio)
  useAudioStreaming();

  const handleGainChange = useCallback(
    (newSettings: GainSettings) => {
      setGain(newSettings);
      useAudioStore.getState().setGainSettings(newSettings);
    },
    [setGain]
  );

  return (
    <div className="app">
      {/* Browser Compatibility Warning */}
      <BrowserWarning />

      {/* Header */}
      <header className="app-header">
        <h1 className="app-title">Session Scribe</h1>
        <p className="app-tagline">
          Real-time transcription and speaker diarization for D&D sessions
        </p>
      </header>

      {/* Main Content */}
      <main className="app-main">
        {/* Audio Controls Column */}
        <div className="controls-panel">
          <section className="control-section">
            <AudioCapture />
          </section>

          <section className="control-section">
            <h2>Audio Levels</h2>
            <div className="audio-meters">
              <AudioLevelMeter label="Microphone" level={audioLevels.mic} />
              <AudioLevelMeter label="System Audio" level={audioLevels.system} />
            </div>
          </section>

          <section className="control-section">
            <h2>Gain Controls</h2>
            <GainControls
              gainSettings={gainSettings}
              onGainChange={handleGainChange}
            />
          </section>
        </div>

        {/* Transcript Display Column */}
        <div className="transcript-panel">
          <TranscriptViewer />
        </div>
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Session Scribe v0.1.0 - Phase 2: Audio Capture</p>
      </footer>
    </div>
  );
}

export default App;
