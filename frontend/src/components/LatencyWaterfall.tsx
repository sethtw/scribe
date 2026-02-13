import React from 'react';
import './LatencyWaterfall.css';

/**
 * Per-chunk timing data from the pipeline.
 */
export interface ChunkTiming {
  chunk_id: number;
  /** Duration of the audio chunk in milliseconds */
  audio_duration_ms: number;
  /** Network latency in milliseconds */
  network_ms: number;
  /** VAD processing time in milliseconds */
  vad_ms: number;
  /** ASR processing time in milliseconds */
  asr_ms: number;
  /** Diarization processing time in milliseconds */
  diarization_ms: number;
  /** Alignment processing time in milliseconds */
  alignment_ms: number;
  /** Total processing time in milliseconds */
  total_ms: number;
  /** Real-time factor (total_ms / audio_duration_ms) */
  rtf: number;
}

/**
 * Stage colors for the waterfall chart.
 */
export const STAGE_COLORS = {
  network: '#6b7280',     // gray
  vad: '#f59e0b',         // amber
  asr: '#3b82f6',         // blue
  diarization: '#8b5cf6', // purple
  alignment: '#10b981',   // green
} as const;

/**
 * Format duration for display.
 */
export function formatDuration(ms: number): string {
  if (ms >= 1000) {
    return `${(ms / 1000).toFixed(2)}s`;
  }
  return `${Math.round(ms)}ms`;
}

export interface LatencyWaterfallProps {
  /** Array of chunk timing data */
  chunks: ChunkTiming[];
  /** Maximum number of chunks to display (shows most recent) */
  maxChunks?: number;
  /** Whether to show the legend */
  showLegend?: boolean;
  /** Additional CSS class */
  className?: string;
}

interface StageSegment {
  name: keyof typeof STAGE_COLORS;
  duration_ms: number;
  color: string;
}

/**
 * LatencyWaterfall - Horizontal bar chart showing per-chunk timing.
 *
 * Features:
 * - Color-coded stages: gray (network), amber (VAD), blue (ASR), purple (diarization)
 * - Highlights chunks where RTF > 1.0 (not real-time)
 * - Shows RTF value for each chunk
 * - Legend showing stage colors
 */
export function LatencyWaterfall({
  chunks,
  maxChunks = 20,
  showLegend = true,
  className = '',
}: LatencyWaterfallProps): React.ReactElement {
  const classNames = ['latency-waterfall', className].filter(Boolean).join(' ');

  // Get most recent chunks
  const displayChunks = chunks.slice(-maxChunks);

  // Calculate scale based on max total time
  const maxTotalMs = Math.max(...displayChunks.map((c) => c.total_ms), 100);

  if (displayChunks.length === 0) {
    return (
      <div className={classNames}>
        <h3 className="latency-waterfall__title">Latency Waterfall</h3>
        <div className="latency-waterfall__empty">No data available</div>
      </div>
    );
  }

  return (
    <div className={classNames}>
      <h3 className="latency-waterfall__title">Latency Waterfall</h3>

      {showLegend && (
        <div className="latency-waterfall__legend">
          <span className="latency-waterfall__legend-title">Legend:</span>
          {Object.entries(STAGE_COLORS).map(([name, color]) => (
            <div key={name} className="latency-waterfall__legend-item">
              <span
                className="latency-waterfall__legend-color"
                style={{ backgroundColor: color }}
              />
              <span className="latency-waterfall__legend-label">
                {name.charAt(0).toUpperCase() + name.slice(1)}
              </span>
            </div>
          ))}
        </div>
      )}

      <div className="latency-waterfall__chart">
        {displayChunks.map((chunk) => {
          const segments: StageSegment[] = [
            { name: 'network', duration_ms: chunk.network_ms, color: STAGE_COLORS.network },
            { name: 'vad', duration_ms: chunk.vad_ms, color: STAGE_COLORS.vad },
            { name: 'asr', duration_ms: chunk.asr_ms, color: STAGE_COLORS.asr },
            { name: 'diarization', duration_ms: chunk.diarization_ms, color: STAGE_COLORS.diarization },
            { name: 'alignment', duration_ms: chunk.alignment_ms, color: STAGE_COLORS.alignment },
          ];

          const isWarning = chunk.rtf >= 1.0;
          const rowClass = [
            'latency-waterfall__row',
            isWarning ? 'latency-waterfall__row--warning' : '',
          ]
            .filter(Boolean)
            .join(' ');

          return (
            <div key={chunk.chunk_id} className={rowClass}>
              <div className="latency-waterfall__label">
                Chunk {chunk.chunk_id}
              </div>
              <div className="latency-waterfall__bar-container">
                <div
                  className="latency-waterfall__bar"
                  style={{ width: `${(chunk.total_ms / maxTotalMs) * 100}%` }}
                >
                  {segments.map((segment) => {
                    if (segment.duration_ms <= 0) return null;
                    const widthPercent = (segment.duration_ms / chunk.total_ms) * 100;
                    return (
                      <div
                        key={segment.name}
                        className="latency-waterfall__segment"
                        style={{
                          width: `${widthPercent}%`,
                          backgroundColor: segment.color,
                        }}
                        title={`${segment.name}: ${formatDuration(segment.duration_ms)}`}
                      />
                    );
                  })}
                </div>
              </div>
              <div className="latency-waterfall__stats">
                <span className="latency-waterfall__duration">
                  {formatDuration(chunk.total_ms)}
                </span>
                <span
                  className={`latency-waterfall__rtf ${
                    isWarning ? 'latency-waterfall__rtf--warning' : ''
                  }`}
                >
                  RTF: {chunk.rtf.toFixed(2)}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
