/**
 * PipelineSettings - UI component for adjusting pipeline parameters
 */

import { useState, useCallback } from 'react';
import { usePipelineConfigStore } from '../store/pipelineConfigStore';
import type { PipelineConfig, ModelSize, DeviceType, ComputeType } from '../types/pipelineConfig';
import {
  PIPELINE_CONFIG_RANGES,
  PIPELINE_CONFIG_LABELS,
  PIPELINE_CONFIG_DESCRIPTIONS,
  VALID_MODEL_SIZES,
  VALID_DEVICES,
  VALID_COMPUTE_TYPES,
} from '../types/pipelineConfig';
import { PIPELINE_PRESETS, applyPreset } from '../config/pipelinePresets';
import './PipelineSettings.css';

// Human-readable labels for model options
const MODEL_SIZE_LABELS: Record<ModelSize, string> = {
  'tiny.en': 'Tiny (fastest, least accurate)',
  'base.en': 'Base (recommended)',
  'small.en': 'Small',
  'medium.en': 'Medium',
  'large-v2': 'Large v2',
  'large-v3': 'Large v3 (most accurate, slowest)',
};

const DEVICE_LABELS: Record<DeviceType, string> = {
  auto: 'Auto (detect)',
  cuda: 'GPU (CUDA)',
  cpu: 'CPU only',
};

const COMPUTE_TYPE_LABELS: Record<ComputeType, string> = {
  int8: 'INT8 (fastest, recommended)',
  float16: 'Float16 (GPU only)',
  float32: 'Float32 (highest precision)',
};

interface PipelineSettingsProps {
  /** Called when user clicks Apply - should send config to backend */
  onApply?: (config: Partial<PipelineConfig>) => void;
  /** Whether the component is disabled (e.g., during recording) */
  disabled?: boolean;
  /** Whether WebSocket is connected to backend */
  isConnected?: boolean;
  /** Additional CSS class name */
  className?: string;
  /** Whether to start expanded */
  defaultExpanded?: boolean;
}

interface SliderProps {
  configKey: keyof typeof PIPELINE_CONFIG_RANGES;
  value: number;
  onChange: (value: number) => void;
  disabled?: boolean;
  showDescription?: boolean;
}

function ConfigSlider({
  configKey,
  value,
  onChange,
  disabled,
  showDescription = false,
}: SliderProps) {
  const range = PIPELINE_CONFIG_RANGES[configKey];
  const label = PIPELINE_CONFIG_LABELS[configKey];
  const description = PIPELINE_CONFIG_DESCRIPTIONS[configKey];

  const formatValue = (val: number): string => {
    // Format based on step size
    if (range.step >= 1) {
      return val.toFixed(0);
    } else if (range.step >= 0.1) {
      return val.toFixed(1);
    } else {
      return val.toFixed(2);
    }
  };

  const handleChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = parseFloat(event.target.value);
    onChange(newValue);
  };

  return (
    <div className="pipeline-settings__slider">
      <div className="pipeline-settings__slider-header">
        <label
          htmlFor={`pipeline-${configKey}`}
          className="pipeline-settings__slider-label"
        >
          {label}
        </label>
        <span className="pipeline-settings__slider-value">{formatValue(value)}</span>
      </div>
      <input
        id={`pipeline-${configKey}`}
        type="range"
        min={range.min}
        max={range.max}
        step={range.step}
        value={value}
        onChange={handleChange}
        disabled={disabled}
        aria-label={label}
        aria-valuetext={formatValue(value)}
      />
      {showDescription && (
        <p className="pipeline-settings__slider-description">{description}</p>
      )}
    </div>
  );
}

export function PipelineSettings({
  onApply,
  disabled = false,
  isConnected = false,
  className = '',
  defaultExpanded = true,
}: PipelineSettingsProps) {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);
  const [showDescriptions, setShowDescriptions] = useState(false);

  const config = usePipelineConfigStore((state) => state.config);
  const isApplied = usePipelineConfigStore((state) => state.isApplied);
  const hasUnsavedChanges = usePipelineConfigStore((state) => state.hasUnsavedChanges);
  const lastAck = usePipelineConfigStore((state) => state.lastAck);
  const updateConfig = usePipelineConfigStore((state) => state.updateConfig);
  const resetToDefaults = usePipelineConfigStore((state) => state.resetToDefaults);
  const getConfigForBackend = usePipelineConfigStore((state) => state.getConfigForBackend);

  const handleApply = useCallback(() => {
    if (onApply) {
      const configToSend = getConfigForBackend();
      onApply(configToSend);
    }
  }, [onApply, getConfigForBackend]);

  const handleSliderChange = useCallback(
    (key: keyof PipelineConfig) => (value: number) => {
      updateConfig({ [key]: value });
    },
    [updateConfig]
  );

  const toggleExpanded = () => setIsExpanded(!isExpanded);
  const toggleDescriptions = () => setShowDescriptions(!showDescriptions);

  // Apply a preset configuration
  const handlePresetChange = useCallback(
    (event: React.ChangeEvent<HTMLSelectElement>) => {
      const presetId = event.target.value;
      if (presetId) {
        const presetConfig = applyPreset(presetId);
        // Update all config values from preset
        updateConfig(presetConfig);
      }
    },
    [updateConfig]
  );

  return (
    <div className={`pipeline-settings ${className}`}>
      <div
        className="pipeline-settings__header"
        onClick={toggleExpanded}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === 'Enter' && toggleExpanded()}
        aria-expanded={isExpanded}
      >
        <h3>
          Pipeline Settings
          <span
            className={`pipeline-settings__expand-icon ${
              isExpanded ? 'pipeline-settings__expand-icon--expanded' : ''
            }`}
          >
            ▼
          </span>
        </h3>
        <span
          className={`pipeline-settings__status ${
            isApplied
              ? 'pipeline-settings__status--applied'
              : hasUnsavedChanges
              ? 'pipeline-settings__status--pending'
              : ''
          }`}
        >
          {isApplied ? 'Applied' : hasUnsavedChanges ? 'Pending' : ''}
        </span>
      </div>

      {isExpanded && (
        <div className="pipeline-settings__content">
          {/* Error display */}
          {lastAck && !lastAck.success && (
            <div className="pipeline-settings__error" role="alert">
              {lastAck.message}
            </div>
          )}

          {/* Presets Section */}
          <div className="pipeline-settings__presets">
            <label htmlFor="pipeline-preset" className="pipeline-settings__preset-label">
              Preset
            </label>
            <select
              id="pipeline-preset"
              className="pipeline-settings__preset-select"
              onChange={handlePresetChange}
              disabled={disabled}
              defaultValue=""
            >
              <option value="" disabled>
                Select a preset...
              </option>
              {PIPELINE_PRESETS.map((preset) => (
                <option key={preset.id} value={preset.id} title={preset.description}>
                  {preset.name}
                </option>
              ))}
            </select>
            <p className="pipeline-settings__preset-description">
              Choose a preset or adjust individual settings below
            </p>
          </div>

          {/* Model Configuration Section */}
          <div className="pipeline-settings__section">
            <h4 className="pipeline-settings__section-title">Model Configuration</h4>
            <div className="pipeline-settings__select-group">
              <label htmlFor="model-size" className="pipeline-settings__select-label">
                {PIPELINE_CONFIG_LABELS.model_size}
              </label>
              <select
                id="model-size"
                className="pipeline-settings__select"
                value={config.model_size}
                onChange={(e) => updateConfig({ model_size: e.target.value as ModelSize })}
                disabled={disabled}
              >
                {VALID_MODEL_SIZES.map((size) => (
                  <option key={size} value={size}>
                    {MODEL_SIZE_LABELS[size]}
                  </option>
                ))}
              </select>
              {showDescriptions && (
                <p className="pipeline-settings__select-description">
                  {PIPELINE_CONFIG_DESCRIPTIONS.model_size}
                </p>
              )}
            </div>
            <div className="pipeline-settings__select-group">
              <label htmlFor="device" className="pipeline-settings__select-label">
                {PIPELINE_CONFIG_LABELS.device}
              </label>
              <select
                id="device"
                className="pipeline-settings__select"
                value={config.device}
                onChange={(e) => updateConfig({ device: e.target.value as DeviceType })}
                disabled={disabled}
              >
                {VALID_DEVICES.map((device) => (
                  <option key={device} value={device}>
                    {DEVICE_LABELS[device]}
                  </option>
                ))}
              </select>
              {showDescriptions && (
                <p className="pipeline-settings__select-description">
                  {PIPELINE_CONFIG_DESCRIPTIONS.device}
                </p>
              )}
            </div>
            <div className="pipeline-settings__select-group">
              <label htmlFor="compute-type" className="pipeline-settings__select-label">
                {PIPELINE_CONFIG_LABELS.compute_type}
              </label>
              <select
                id="compute-type"
                className="pipeline-settings__select"
                value={config.compute_type}
                onChange={(e) => updateConfig({ compute_type: e.target.value as ComputeType })}
                disabled={disabled}
              >
                {VALID_COMPUTE_TYPES.map((type) => (
                  <option key={type} value={type}>
                    {COMPUTE_TYPE_LABELS[type]}
                  </option>
                ))}
              </select>
              {showDescriptions && (
                <p className="pipeline-settings__select-description">
                  {PIPELINE_CONFIG_DESCRIPTIONS.compute_type}
                </p>
              )}
            </div>
          </div>

          {/* VAD Section */}
          <div className="pipeline-settings__section">
            <h4 className="pipeline-settings__section-title">Voice Detection</h4>
            <ConfigSlider
              configKey="vad_threshold"
              value={config.vad_threshold}
              onChange={handleSliderChange('vad_threshold')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="min_speech_duration_ms"
              value={config.min_speech_duration_ms}
              onChange={handleSliderChange('min_speech_duration_ms')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="min_silence_duration_ms"
              value={config.min_silence_duration_ms}
              onChange={handleSliderChange('min_silence_duration_ms')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
          </div>

          {/* Timing Section */}
          <div className="pipeline-settings__section">
            <h4 className="pipeline-settings__section-title">Timing</h4>
            <ConfigSlider
              configKey="min_silence_to_segment"
              value={config.min_silence_to_segment}
              onChange={handleSliderChange('min_silence_to_segment')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="min_speech_duration"
              value={config.min_speech_duration}
              onChange={handleSliderChange('min_speech_duration')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="max_segment_duration"
              value={config.max_segment_duration}
              onChange={handleSliderChange('max_segment_duration')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
          </div>

          {/* Interim Updates Section */}
          <div className="pipeline-settings__section">
            <h4 className="pipeline-settings__section-title">Interim Updates</h4>
            <ConfigSlider
              configKey="inactivity_timeout"
              value={config.inactivity_timeout}
              onChange={handleSliderChange('inactivity_timeout')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="interim_interval"
              value={config.interim_interval}
              onChange={handleSliderChange('interim_interval')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="max_interim_duration"
              value={config.max_interim_duration}
              onChange={handleSliderChange('max_interim_duration')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
          </div>

          {/* Advanced Section */}
          <div className="pipeline-settings__section">
            <h4 className="pipeline-settings__section-title">Advanced</h4>
            <ConfigSlider
              configKey="max_buffer_seconds"
              value={config.max_buffer_seconds}
              onChange={handleSliderChange('max_buffer_seconds')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
            <ConfigSlider
              configKey="overlap_threshold"
              value={config.overlap_threshold}
              onChange={handleSliderChange('overlap_threshold')}
              disabled={disabled}
              showDescription={showDescriptions}
            />
          </div>

          {/* Actions */}
          <div className="pipeline-settings__actions">
            <button
              className="pipeline-settings__button pipeline-settings__button--secondary"
              onClick={toggleDescriptions}
              type="button"
            >
              {showDescriptions ? 'Hide Help' : 'Show Help'}
            </button>
            <button
              className="pipeline-settings__button pipeline-settings__button--secondary"
              onClick={resetToDefaults}
              disabled={disabled}
              type="button"
            >
              Reset
            </button>
            <button
              className="pipeline-settings__button pipeline-settings__button--primary"
              onClick={handleApply}
              disabled={disabled || !hasUnsavedChanges || !isConnected}
              type="button"
            >
              Apply
            </button>
          </div>

          {/* Auto-apply notice when not connected */}
          {!isConnected && hasUnsavedChanges && (
            <p className="pipeline-settings__auto-apply-notice">
              Settings will be applied automatically when recording starts
            </p>
          )}
        </div>
      )}
    </div>
  );
}
