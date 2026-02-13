/**
 * Session Scribe - D&D Session Transcription App
 */

import { useCallback } from 'react';
import { BrowserWarning } from './components/BrowserWarning';
import { AudioCapture } from './components/AudioCapture';
import { BatchUpload } from './components/BatchUpload';
import { AudioLevelMeter } from './components/AudioLevelMeter';
import { GainControls } from './components/GainControls';
import { PipelineSettings } from './components/PipelineSettings';
import { TelemetryPanel } from './components/TelemetryPanel';
import { TranscriptViewer } from './components/TranscriptViewer';
import { useAudioStore } from './store/audioStore';
import { useTranscriptStore } from './store/transcriptStore';
import { useAudioCapture } from './hooks/useAudioCapture';
import { useWebSocket } from './hooks/useWebSocket';
import { useAudioStreaming } from './hooks/useAudioStreaming';
import type { GainSettings } from './types/audio';
import type { PipelineConfig } from './types/pipelineConfig';
import './App.css';

function App() {
  const { audioLevels, gainSettings } = useAudioStore();
  const isConnected = useTranscriptStore((state) => state.isConnected);
  const { setGain } = useAudioCapture();

  // Initialize WebSocket connection (auto-connects when recording starts)
  const { sendConfiguration } = useWebSocket();

  // Connect audio capture to WebSocket (records and sends audio)
  useAudioStreaming();

  const handleGainChange = useCallback(
    (newSettings: GainSettings) => {
      setGain(newSettings);
      useAudioStore.getState().setGainSettings(newSettings);
    },
    [setGain]
  );

  // Send pipeline configuration to backend
  const handleApplyConfig = useCallback(
    (config: Partial<PipelineConfig>) => {
      sendConfiguration(config, true);
    },
    [sendConfiguration]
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

          <section className="control-section">
            <PipelineSettings
              onApply={handleApplyConfig}
              isConnected={isConnected}
              defaultExpanded={false}
            />
          </section>

          <section className="control-section">
            <TelemetryPanel defaultExpanded={false} />
          </section>

          <section className="control-section">
            <BatchUpload />
          </section>
        </div>

        {/* Transcript Display Column */}
        <div className="transcript-panel">
          <TranscriptViewer />
        </div>
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Session Scribe v0.2.0 - Pipeline Settings</p>
      </footer>
    </div>
  );
}

export default App;
