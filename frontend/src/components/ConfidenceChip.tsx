import React, { useState } from 'react';
import './ConfidenceChip.css';

export type ConfidenceLevel = 'high' | 'medium' | 'low' | 'unknown';

/**
 * Determine confidence level from Whisper's avg_logprob.
 *
 * avg_logprob ranges from negative infinity to 0, where:
 * - Values close to 0 indicate high confidence
 * - More negative values indicate lower confidence
 *
 * Thresholds based on Whisper documentation and empirical testing:
 * - > -0.5: High confidence (typical for clear speech)
 * - -1.0 to -0.5: Medium confidence (some uncertainty)
 * - < -1.0: Low confidence (likely hallucination or noise)
 */
export function getConfidenceLevel(avgLogprob: number | null | undefined): ConfidenceLevel {
  if (avgLogprob === null || avgLogprob === undefined) {
    return 'unknown';
  }

  if (avgLogprob > -0.5) {
    return 'high';
  } else if (avgLogprob >= -1.0) {
    return 'medium';
  } else {
    return 'low';
  }
}

/**
 * Get color for confidence level.
 *
 * Color scale:
 * - Green (#22c55e): High confidence - reliable transcription
 * - Yellow (#eab308): Medium confidence - review recommended
 * - Red (#ef4444): Low confidence - likely hallucination
 * - Gray (#9ca3af): Unknown - no confidence data available
 */
export function getConfidenceColor(level: ConfidenceLevel): string {
  switch (level) {
    case 'high':
      return '#22c55e'; // green-500
    case 'medium':
      return '#eab308'; // yellow-500
    case 'low':
      return '#ef4444'; // red-500
    case 'unknown':
    default:
      return '#9ca3af'; // gray-400
  }
}

export interface ConfidenceChipProps {
  /** The text content to display */
  text: string;
  /** Whisper's average log probability for this segment */
  avgLogprob?: number | null;
  /** Probability that segment contains no speech (0-1) */
  noSpeechProb?: number;
  /** Compression ratio from Whisper (high values indicate repetition) */
  compressionRatio?: number;
  /** Whether this segment is flagged as likely hallucination */
  isLikelyHallucination?: boolean;
  /** Whether to show tooltip on hover */
  showTooltip?: boolean;
  /** Click handler */
  onClick?: () => void;
  /** Additional CSS class */
  className?: string;
}

/**
 * ConfidenceChip displays transcribed text with visual confidence indicators.
 *
 * Features:
 * - Color-coded based on Whisper's avg_logprob
 * - Hallucination warning indicator
 * - High no-speech probability indicator
 * - Hover tooltip with detailed metrics
 */
export function ConfidenceChip({
  text,
  avgLogprob,
  noSpeechProb,
  compressionRatio,
  isLikelyHallucination = false,
  showTooltip = false,
  onClick,
  className = '',
}: ConfidenceChipProps): React.ReactElement {
  const [isHovered, setIsHovered] = useState(false);

  const level = getConfidenceLevel(avgLogprob);
  const color = getConfidenceColor(level);

  const showNoSpeechWarning = noSpeechProb !== undefined && noSpeechProb > 0.5;

  const classNames = [
    'confidence-chip',
    `confidence-chip--${level}`,
    isLikelyHallucination ? 'confidence-chip--hallucination' : '',
    onClick ? 'confidence-chip--clickable' : '',
    className,
  ].filter(Boolean).join(' ');

  const handleMouseEnter = () => setIsHovered(true);
  const handleMouseLeave = () => setIsHovered(false);

  return (
    <span
      className={classNames}
      style={{ '--confidence-color': color } as React.CSSProperties}
      onClick={onClick}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
    >
      <span className="confidence-chip__text">{text}</span>

      {isLikelyHallucination && (
        <span
          className="confidence-chip__warning"
          title="Likely hallucination - low confidence transcription"
        >
          ⚠️
        </span>
      )}

      {showNoSpeechWarning && (
        <span
          className="confidence-chip__no-speech"
          title="High no-speech probability - may be noise"
        >
          🔇
        </span>
      )}

      {showTooltip && isHovered && (
        <span className="confidence-chip__tooltip">
          <div className="confidence-chip__tooltip-row">
            <span>avg_logprob:</span>
            <span>{avgLogprob?.toFixed(3) ?? 'N/A'}</span>
          </div>
          {noSpeechProb !== undefined && (
            <div className="confidence-chip__tooltip-row">
              <span>no_speech_prob:</span>
              <span>{noSpeechProb.toFixed(3)}</span>
            </div>
          )}
          {compressionRatio !== undefined && (
            <div className="confidence-chip__tooltip-row">
              <span>compression_ratio:</span>
              <span>{compressionRatio.toFixed(2)}</span>
            </div>
          )}
          <div className="confidence-chip__tooltip-row">
            <span>confidence:</span>
            <span>{level}</span>
          </div>
        </span>
      )}
    </span>
  );
}
