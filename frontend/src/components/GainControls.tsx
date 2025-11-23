/**
 * GainControls - Sliders for adjusting microphone and system audio gain
 */

import { GAIN_DEFAULTS } from '../config/audio';
import type { GainSettings } from '../types/audio';
import './GainControls.css';

interface GainControlsProps {
  gainSettings: GainSettings;
  onGainChange: (settings: GainSettings) => void;
  className?: string;
  disabled?: boolean;
}

export function GainControls({
  gainSettings,
  onGainChange,
  className = '',
  disabled = false,
}: GainControlsProps) {
  const formatGainValue = (value: number): string => {
    if (value === 0) return '0 dB';
    return `${value > 0 ? '+' : ''}${value} dB`;
  };

  const handleMicrophoneChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const value = parseInt(event.target.value, 10);
    onGainChange({
      ...gainSettings,
      microphone: value,
    });
  };

  const handleSystemChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const value = parseInt(event.target.value, 10);
    onGainChange({
      ...gainSettings,
      system: value,
    });
  };

  const handleReset = () => {
    onGainChange({ ...GAIN_DEFAULTS });
  };

  return (
    <div className={`gain-controls ${className}`}>
      <h3>Gain Controls</h3>

      <div className="gain-slider">
        <label htmlFor="microphone-gain">
          Microphone Gain
          <span className="gain-value">{formatGainValue(gainSettings.microphone)}</span>
        </label>
        <input
          id="microphone-gain"
          type="range"
          min={-20}
          max={20}
          step={1}
          value={gainSettings.microphone}
          onChange={handleMicrophoneChange}
          disabled={disabled}
          aria-label="Microphone gain control"
          aria-valuetext={formatGainValue(gainSettings.microphone)}
        />
      </div>

      <div className="gain-slider">
        <label htmlFor="system-gain">
          System Audio Gain
          <span className="gain-value">{formatGainValue(gainSettings.system)}</span>
        </label>
        <input
          id="system-gain"
          type="range"
          min={-30}
          max={0}
          step={1}
          value={gainSettings.system}
          onChange={handleSystemChange}
          disabled={disabled}
          aria-label="System audio gain control"
          aria-valuetext={formatGainValue(gainSettings.system)}
        />
      </div>

      <button
        onClick={handleReset}
        disabled={disabled}
        className="reset-button"
        aria-label="Reset gain to defaults"
      >
        Reset to Defaults
      </button>
    </div>
  );
}
