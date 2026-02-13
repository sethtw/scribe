import React, { useState, useCallback, useEffect } from 'react';
import { useDebugStore } from '../store/debugStore';
import type { DebugModeOptions } from '../types/debug';
import './DebugPanel.css';

export interface DebugPanelProps {
  /** Whether to start expanded */
  defaultExpanded?: boolean;
  /** Additional CSS class */
  className?: string;
  /** Callback when debug mode changes - used to send to backend */
  onDebugModeChange?: (enabled: boolean, options: DebugModeOptions) => void;
}

/**
 * DebugPanel - Collapsible container for pipeline debugging tools.
 *
 * Features:
 * - Toggle debug mode on/off
 * - Configure which debug streams to enable
 * - View live statistics (VAD traces, ASR traces, hallucinations)
 * - Export debug data to JSON
 * - Clear collected data
 */
export function DebugPanel({
  defaultExpanded = false,
  className = '',
  onDebugModeChange,
}: DebugPanelProps): React.ReactElement {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);

  const {
    debugMode,
    vadTraces,
    asrTraces,
    latestVADTrace,
    hallucinationCount,
    averageLogprob,
    setDebugMode,
    updateDebugOptions,
    clearVADTraces,
    clearASRTraces,
    exportToJSON,
  } = useDebugStore();

  // Send debug mode changes to backend
  useEffect(() => {
    if (onDebugModeChange) {
      onDebugModeChange(debugMode.enabled, debugMode.options);
    }
  }, [debugMode.enabled, debugMode.options, onDebugModeChange]);

  const handleToggleExpand = useCallback(() => {
    setIsExpanded((prev) => !prev);
  }, []);

  const handleDebugModeToggle = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      setDebugMode(e.target.checked);
    },
    [setDebugMode]
  );

  const handleOptionToggle = useCallback(
    (option: 'vad_traces' | 'asr_confidence' | 'telemetry') => {
      return (e: React.ChangeEvent<HTMLInputElement>) => {
        updateDebugOptions({ [option]: e.target.checked });
      };
    },
    [updateDebugOptions]
  );

  const handleExport = useCallback(() => {
    const json = exportToJSON();
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `debug-export-${new Date().toISOString().slice(0, 19)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }, [exportToJSON]);

  const handleClear = useCallback(() => {
    clearVADTraces();
    clearASRTraces();
  }, [clearVADTraces, clearASRTraces]);

  const classNames = ['debug-panel', className].filter(Boolean).join(' ');

  return (
    <div className={classNames}>
      <div className="debug-panel__header" onClick={handleToggleExpand}>
        <span className="debug-panel__title">Debug Tools</span>
        <button
          className="debug-panel__toggle"
          aria-label={isExpanded ? 'Collapse debug panel' : 'Expand debug panel'}
          type="button"
        >
          {isExpanded ? '▼' : '▶'}
        </button>
      </div>

      {isExpanded && (
        <div className="debug-panel__content">
          {/* Debug Mode Toggle */}
          <div className="debug-panel__section">
            <label className="debug-panel__checkbox-label">
              <input
                type="checkbox"
                checked={debugMode.enabled}
                onChange={handleDebugModeToggle}
                aria-label="Enable debug mode"
              />
              <span>Debug Mode</span>
            </label>
          </div>

          {/* Debug Options */}
          <div className="debug-panel__section">
            <h4 className="debug-panel__section-title">Options</h4>
            <label className="debug-panel__checkbox-label">
              <input
                type="checkbox"
                checked={debugMode.options.vad_traces}
                onChange={handleOptionToggle('vad_traces')}
                aria-label="VAD traces"
              />
              <span>VAD Traces</span>
            </label>
            <label className="debug-panel__checkbox-label">
              <input
                type="checkbox"
                checked={debugMode.options.asr_confidence}
                onChange={handleOptionToggle('asr_confidence')}
                aria-label="ASR confidence"
              />
              <span>ASR Confidence</span>
            </label>
            <label className="debug-panel__checkbox-label">
              <input
                type="checkbox"
                checked={debugMode.options.telemetry}
                onChange={handleOptionToggle('telemetry')}
                aria-label="Telemetry"
              />
              <span>Telemetry</span>
            </label>
          </div>

          {/* Statistics */}
          <div className="debug-panel__section">
            <h4 className="debug-panel__section-title">Statistics</h4>
            <div className="debug-panel__stats">
              <div className="debug-panel__stat">
                <span className="debug-panel__stat-label">VAD Traces:</span>
                <span className="debug-panel__stat-value">{vadTraces.length}</span>
              </div>
              <div className="debug-panel__stat">
                <span className="debug-panel__stat-label">ASR Traces:</span>
                <span className="debug-panel__stat-value">{asrTraces.length}</span>
              </div>
              <div className="debug-panel__stat">
                <span className="debug-panel__stat-label">Hallucinations:</span>
                <span className="debug-panel__stat-value debug-panel__stat-value--warning">
                  {hallucinationCount}
                </span>
              </div>
              <div className="debug-panel__stat">
                <span className="debug-panel__stat-label">Avg LogProb:</span>
                <span className="debug-panel__stat-value">
                  {averageLogprob !== null ? averageLogprob.toFixed(3) : 'N/A'}
                </span>
              </div>
              {latestVADTrace && (
                <div className="debug-panel__stat">
                  <span className="debug-panel__stat-label">VAD Prob:</span>
                  <span
                    className={`debug-panel__stat-value ${
                      latestVADTrace.is_triggered
                        ? 'debug-panel__stat-value--success'
                        : ''
                    }`}
                  >
                    {latestVADTrace.silero_probability.toFixed(2)}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="debug-panel__actions">
            <button
              className="debug-panel__button debug-panel__button--export"
              onClick={handleExport}
              aria-label="Export debug data"
              type="button"
            >
              Export JSON
            </button>
            <button
              className="debug-panel__button debug-panel__button--clear"
              onClick={handleClear}
              aria-label="Clear debug data"
              type="button"
            >
              Clear Data
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
