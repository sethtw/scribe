/**
 * TelemetryPanel - Real-time performance metrics display
 *
 * Shows pipeline performance telemetry including:
 * - Real-time factor (RTF) with color-coded health indicator
 * - End-to-end latency
 * - Queue wait time
 * - Per-stage breakdown (VAD, ASR, diarization, alignment)
 * - Error count
 */

import { useState } from 'react';
import { useTelemetryStore } from '../store/telemetryStore';
import {
  getHealthColor,
  getHealthLabel,
  formatMs,
  getStagePercentages,
  type StageName,
} from '../types/telemetry';
import './TelemetryPanel.css';

interface TelemetryPanelProps {
  /** Additional CSS class name */
  className?: string;
  /** Whether to start expanded (default: false) */
  defaultExpanded?: boolean;
}

/** Stage colors for visualization */
const STAGE_COLORS: Record<StageName, string> = {
  vad: '#f59e0b',      // Amber
  asr: '#3b82f6',      // Blue
  diarization: '#8b5cf6', // Purple
  alignment: '#10b981', // Emerald
};

/** Stage display names */
const STAGE_NAMES: Record<StageName, string> = {
  vad: 'VAD',
  asr: 'ASR',
  diarization: 'Diarization',
  alignment: 'Alignment',
};

export function TelemetryPanel({
  className = '',
  defaultExpanded = false,
}: TelemetryPanelProps) {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);
  const { summary, lastUpdate, isEnabled, setEnabled } = useTelemetryStore();

  const healthColor = getHealthColor(summary.real_time_factor);
  const healthLabel = getHealthLabel(summary.real_time_factor);
  const stagePercentages = getStagePercentages(summary);

  // Format timestamp
  const lastUpdateStr = lastUpdate > 0
    ? new Date(lastUpdate * 1000).toLocaleTimeString()
    : 'Never';

  return (
    <div className={`telemetry-panel ${className}`}>
      <div
        className="telemetry-panel__header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <h3>
          <span className={`telemetry-panel__health-dot telemetry-panel__health-dot--${healthColor}`} />
          Performance
        </h3>
        <div className="telemetry-panel__header-right">
          <span className={`telemetry-panel__rtf telemetry-panel__rtf--${healthColor}`}>
            {summary.real_time_factor.toFixed(2)}x RTF
          </span>
          <span
            className={`telemetry-panel__expand-icon ${isExpanded ? 'telemetry-panel__expand-icon--expanded' : ''}`}
          >
            ▼
          </span>
        </div>
      </div>

      {isExpanded && (
        <div className="telemetry-panel__content">
          {/* Health Status */}
          <div className="telemetry-panel__health">
            <div className={`telemetry-panel__health-badge telemetry-panel__health-badge--${healthColor}`}>
              {healthLabel}
            </div>
            <span className="telemetry-panel__chunks">
              {summary.chunks_processed} chunks
            </span>
            {summary.error_count > 0 && (
              <span className="telemetry-panel__errors">
                {summary.error_count} errors
              </span>
            )}
          </div>

          {/* Key Metrics */}
          <div className="telemetry-panel__metrics">
            <div className="telemetry-panel__metric">
              <span className="telemetry-panel__metric-label">End-to-End</span>
              <span className="telemetry-panel__metric-value">
                {formatMs(summary.avg_end_to_end_ms)}
              </span>
            </div>
            <div className="telemetry-panel__metric">
              <span className="telemetry-panel__metric-label">Processing</span>
              <span className="telemetry-panel__metric-value">
                {formatMs(summary.avg_processing_ms)}
              </span>
            </div>
            <div className="telemetry-panel__metric">
              <span className="telemetry-panel__metric-label">Queue Wait</span>
              <span className="telemetry-panel__metric-value">
                {formatMs(summary.avg_queue_wait_ms)}
              </span>
            </div>
            <div className="telemetry-panel__metric">
              <span className="telemetry-panel__metric-label">Buffer</span>
              <span className="telemetry-panel__metric-value">
                {(summary.buffer_high_water_mark / 16000).toFixed(1)}s
              </span>
            </div>
          </div>

          {/* Stage Breakdown */}
          <div className="telemetry-panel__stages">
            <div className="telemetry-panel__stages-title">Stage Breakdown</div>
            <div className="telemetry-panel__stages-bar">
              {(Object.keys(stagePercentages) as StageName[]).map((stage) => {
                const pct = stagePercentages[stage];
                if (pct === 0) return null;
                return (
                  <div
                    key={stage}
                    className="telemetry-panel__stage-segment"
                    style={{
                      width: `${pct}%`,
                      backgroundColor: STAGE_COLORS[stage],
                    }}
                    title={`${STAGE_NAMES[stage]}: ${pct.toFixed(1)}%`}
                  />
                );
              })}
            </div>
            <div className="telemetry-panel__stages-legend">
              {(Object.keys(STAGE_COLORS) as StageName[]).map((stage) => (
                <div key={stage} className="telemetry-panel__legend-item">
                  <span
                    className="telemetry-panel__legend-color"
                    style={{ backgroundColor: STAGE_COLORS[stage] }}
                  />
                  <span className="telemetry-panel__legend-label">
                    {STAGE_NAMES[stage]}
                  </span>
                  <span className="telemetry-panel__legend-value">
                    {formatMs(summary[`${stage}_avg_ms` as keyof typeof summary] as number)}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Footer */}
          <div className="telemetry-panel__footer">
            <span className="telemetry-panel__update-time">
              Last update: {lastUpdateStr}
            </span>
            <button
              className="telemetry-panel__toggle"
              onClick={(e) => {
                e.stopPropagation();
                setEnabled(!isEnabled);
              }}
            >
              {isEnabled ? 'Disable' : 'Enable'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default TelemetryPanel;
