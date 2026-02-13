import React, { useRef, useEffect, useMemo, useCallback, useState } from 'react';
import WaveSurfer from 'wavesurfer.js';
import type { VADDebugTrace } from '../types/debug';
import './VADInspector.css';

/**
 * Colors for VAD visualization.
 */
export const VAD_COLORS = {
  speech: 'rgba(34, 197, 94, 0.3)',      // green with transparency
  silence: 'rgba(148, 163, 184, 0.2)',   // gray with transparency
  threshold: '#ef4444',                   // red line
  probability: '#3b82f6',                 // blue line
  waveform: '#6b7280',                    // gray waveform
} as const;

/**
 * A detected speech/silence region.
 */
export interface VADRegion {
  start: number;
  end: number;
  isSpeech: boolean;
}

export interface VADInspectorProps {
  /** Array of VAD debug traces */
  traces: VADDebugTrace[];
  /** Current threshold value (0-1) */
  threshold?: number;
  /** Callback when threshold is changed */
  onThresholdChange?: (threshold: number) => void;
  /** Whether threshold can be edited */
  allowThresholdEdit?: boolean;
  /** Audio URL to display waveform */
  audioUrl?: string;
  /** Audio blob to display waveform */
  audioBlob?: Blob;
  /** Compact mode (hide statistics) */
  compact?: boolean;
  /** Additional CSS class */
  className?: string;
}

/**
 * VADInspector - Visualize VAD decision boundary with waveform overlay.
 *
 * Features:
 * - Audio waveform display with wavesurfer.js
 * - VAD probability curve overlay
 * - Threshold line (draggable for live tuning)
 * - Color-coded speech/silence regions
 * - Statistics display
 */
export function VADInspector({
  traces,
  threshold = 0.5,
  onThresholdChange,
  allowThresholdEdit = true,
  audioUrl,
  audioBlob,
  compact = false,
  className = '',
}: VADInspectorProps): React.ReactElement {
  const waveformRef = useRef<HTMLDivElement>(null);
  const wavesurferRef = useRef<WaveSurfer | null>(null);
  const [_isReady, setIsReady] = useState(false);

  // Initialize wavesurfer
  useEffect(() => {
    if (!waveformRef.current || traces.length === 0) return;

    const ws = WaveSurfer.create({
      container: waveformRef.current,
      waveColor: VAD_COLORS.waveform,
      progressColor: '#9ca3af',
      cursorColor: '#3b82f6',
      height: compact ? 60 : 100,
      normalize: true,
      interact: true,
    });

    wavesurferRef.current = ws;

    ws.on('ready', () => {
      setIsReady(true);
    });

    // Load audio if provided
    if (audioUrl) {
      ws.load(audioUrl);
    } else if (audioBlob) {
      ws.loadBlob(audioBlob);
    }

    return () => {
      ws.destroy();
      wavesurferRef.current = null;
      setIsReady(false);
    };
  }, [audioUrl, audioBlob, compact, traces.length]);

  // Compute regions from traces
  const regions = useMemo((): VADRegion[] => {
    if (traces.length === 0) return [];

    const result: VADRegion[] = [];
    let currentRegion: VADRegion | null = null;

    for (const trace of traces) {
      const isSpeech = trace.is_triggered;

      if (!currentRegion) {
        currentRegion = {
          start: trace.timestamp_start,
          end: trace.timestamp_end,
          isSpeech,
        };
      } else if (currentRegion.isSpeech === isSpeech) {
        // Extend current region
        currentRegion.end = trace.timestamp_end;
      } else {
        // Save current and start new
        result.push(currentRegion);
        currentRegion = {
          start: trace.timestamp_start,
          end: trace.timestamp_end,
          isSpeech,
        };
      }
    }

    if (currentRegion) {
      result.push(currentRegion);
    }

    return result;
  }, [traces]);

  // Compute statistics
  const stats = useMemo(() => {
    if (traces.length === 0) {
      return { speechRatio: 0, currentProbability: 0, chunkCount: 0 };
    }

    const speechChunks = traces.filter((t) => t.is_triggered).length;
    const latestTrace = traces[traces.length - 1];

    return {
      speechRatio: (speechChunks / traces.length) * 100,
      currentProbability: latestTrace.silero_probability,
      chunkCount: traces.length,
    };
  }, [traces]);

  // Handle threshold change
  const handleThresholdChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const value = parseFloat(e.target.value);
      onThresholdChange?.(value);
    },
    [onThresholdChange]
  );

  // Compute probability curve points for SVG
  const probabilityCurve = useMemo(() => {
    if (traces.length === 0) return '';

    const totalDuration = traces[traces.length - 1].timestamp_end;
    const points = traces.map((trace) => {
      const x = ((trace.timestamp_start + trace.timestamp_end) / 2 / totalDuration) * 100;
      const y = (1 - trace.silero_probability) * 100;
      return `${x},${y}`;
    });

    return `M ${points.join(' L ')}`;
  }, [traces]);

  const classNames = [
    'vad-inspector',
    compact ? 'vad-inspector--compact' : '',
    className,
  ]
    .filter(Boolean)
    .join(' ');

  if (traces.length === 0) {
    return (
      <div className={classNames}>
        <h3 className="vad-inspector__title">VAD Inspector</h3>
        <div className="vad-inspector__empty">No VAD data available</div>
      </div>
    );
  }

  const totalDuration = traces[traces.length - 1].timestamp_end;

  return (
    <div className={classNames}>
      <h3 className="vad-inspector__title">VAD Inspector</h3>

      {/* Waveform and Overlay Container */}
      <div className="vad-inspector__visualization">
        {/* Waveform */}
        <div className="vad-inspector__waveform" ref={waveformRef} />

        {/* Probability Overlay */}
        <div className="vad-inspector__probability">
          <svg viewBox="0 0 100 100" preserveAspectRatio="none">
            {/* Probability curve */}
            <path
              d={probabilityCurve}
              fill="none"
              stroke={VAD_COLORS.probability}
              strokeWidth="2"
              vectorEffect="non-scaling-stroke"
            />

            {/* Threshold line */}
            <line
              className="vad-inspector__threshold-line"
              x1="0"
              y1={(1 - threshold) * 100}
              x2="100"
              y2={(1 - threshold) * 100}
              stroke={VAD_COLORS.threshold}
              strokeWidth="1"
              strokeDasharray="4 2"
              vectorEffect="non-scaling-stroke"
            />
          </svg>
        </div>

        {/* Speech/Silence Regions */}
        <div className="vad-inspector__regions">
          {regions.map((region, idx) => {
            const left = (region.start / totalDuration) * 100;
            const width = ((region.end - region.start) / totalDuration) * 100;
            const regionClass = region.isSpeech
              ? 'vad-inspector__region vad-inspector__region--speech'
              : 'vad-inspector__region vad-inspector__region--silence';

            return (
              <div
                key={idx}
                className={regionClass}
                style={{ left: `${left}%`, width: `${width}%` }}
                title={`${region.isSpeech ? 'Speech' : 'Silence'}: ${region.start.toFixed(2)}s - ${region.end.toFixed(2)}s`}
              />
            );
          })}
        </div>
      </div>

      {/* Controls */}
      <div className="vad-inspector__controls">
        <label className="vad-inspector__threshold-control">
          <span>Threshold: {threshold.toFixed(2)}</span>
          <input
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={threshold}
            onChange={handleThresholdChange}
            disabled={!allowThresholdEdit}
            aria-label="VAD threshold"
          />
        </label>
      </div>

      {/* Statistics */}
      {!compact && (
        <div className="vad-inspector__stats">
          <div className="vad-inspector__stat">
            <span className="vad-inspector__stat-label">Current Prob:</span>
            <span className="vad-inspector__stat-value">
              {stats.currentProbability.toFixed(2)}
            </span>
          </div>
          <div className="vad-inspector__stat">
            <span className="vad-inspector__stat-label">Speech Ratio:</span>
            <span className="vad-inspector__stat-value">
              {stats.speechRatio.toFixed(0)}%
            </span>
          </div>
          <div className="vad-inspector__stat">
            <span className="vad-inspector__stat-label">Chunks:</span>
            <span className="vad-inspector__stat-value">{stats.chunkCount}</span>
          </div>
        </div>
      )}
    </div>
  );
}
