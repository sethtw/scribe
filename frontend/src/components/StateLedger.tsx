import React, { useRef, useEffect } from 'react';
import './StateLedger.css';

/**
 * Types of state transitions in the transcript pipeline.
 */
export type TransitionType = 'partial' | 'final' | 'merge' | 'replace' | 'collision';

/**
 * A state transition event in the transcript pipeline.
 */
export interface StateTransition {
  /** Unique identifier for this transition */
  id: string;
  /** Wall-clock timestamp of the transition */
  timestamp: number;
  /** Type of transition */
  type: TransitionType;
  /** Segment ID involved in the transition */
  segment_id: string;
  /** Start time in audio stream (seconds) */
  start_time: number;
  /** End time in audio stream (seconds) */
  end_time: number;
  /** Text content (may be truncated for display) */
  text: string;
  /** Whether this transition caused a timestamp collision */
  is_collision: boolean;
  /** Previous segment ID (for merge/replace operations) */
  previous_segment_id?: string;
}

/**
 * Colors for different transition types.
 */
export const TRANSITION_COLORS = {
  partial: '#94a3b8',   // gray - tentative data
  final: '#22c55e',     // green - confirmed data
  merge: '#3b82f6',     // blue - combining segments
  replace: '#f59e0b',   // amber - overwriting
  collision: '#ef4444', // red - timestamp conflict
} as const;

/**
 * Format a timestamp for display.
 */
export function formatTimestamp(timestamp: number): string {
  const date = new Date(timestamp);
  const hours = date.getHours().toString().padStart(2, '0');
  const minutes = date.getMinutes().toString().padStart(2, '0');
  const seconds = date.getSeconds().toString().padStart(2, '0');
  const ms = date.getMilliseconds().toString().padStart(3, '0');
  return `${hours}:${minutes}:${seconds}.${ms}`;
}

export interface StateLedgerProps {
  /** Array of state transitions to display */
  transitions: StateTransition[];
  /** Maximum number of entries to display (shows most recent) */
  maxEntries?: number;
  /** Whether to auto-scroll to newest entries */
  autoScroll?: boolean;
  /** Additional CSS class */
  className?: string;
}

/**
 * StateLedger - Vertical timeline of state transitions in the transcript pipeline.
 *
 * Features:
 * - Shows PARTIAL, FINAL, MERGE, REPLACE events
 * - Highlights timestamp collisions in red
 * - Displays segment timing and text preview
 * - Auto-scrolls to newest entries (optional)
 */
export function StateLedger({
  transitions,
  maxEntries = 50,
  autoScroll = false,
  className = '',
}: StateLedgerProps): React.ReactElement {
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new entries are added
  useEffect(() => {
    if (autoScroll && scrollRef.current) {
      scrollRef.current.scrollTop = 0;
    }
  }, [transitions.length, autoScroll]);

  const classNames = ['state-ledger', className].filter(Boolean).join(' ');

  // Get most recent entries, sorted newest first
  const displayTransitions = [...transitions]
    .sort((a, b) => b.timestamp - a.timestamp)
    .slice(0, maxEntries);

  if (displayTransitions.length === 0) {
    return (
      <div className={classNames}>
        <h3 className="state-ledger__title">State Ledger</h3>
        <div className="state-ledger__empty">No transitions recorded</div>
      </div>
    );
  }

  return (
    <div className={classNames}>
      <h3 className="state-ledger__title">State Ledger</h3>
      <div className="state-ledger__entries" ref={scrollRef}>
        {displayTransitions.map((transition) => {
          const entryClass = [
            'state-ledger__entry',
            transition.is_collision ? 'state-ledger__entry--collision' : '',
          ]
            .filter(Boolean)
            .join(' ');

          const typeClass = `state-ledger__type state-ledger__type--${transition.type}`;

          return (
            <div key={transition.id} className={entryClass}>
              <div className="state-ledger__header">
                <span className="state-ledger__timestamp">
                  {formatTimestamp(transition.timestamp)}
                </span>
                <span className={typeClass}>
                  {transition.type.toUpperCase()}
                </span>
                {transition.is_collision && (
                  <span
                    className="state-ledger__collision-icon"
                    title="Timestamp collision detected"
                  >
                    ⚠️
                  </span>
                )}
              </div>
              <div className="state-ledger__content">
                <div className="state-ledger__timing">
                  {transition.start_time.toFixed(2)}s - {transition.end_time.toFixed(2)}s
                </div>
                <div className="state-ledger__text" title={transition.text}>
                  {transition.text.length > 50
                    ? `${transition.text.slice(0, 50)}...`
                    : transition.text}
                </div>
              </div>
              <div className="state-ledger__segment-id">
                {transition.segment_id}
                {transition.previous_segment_id && (
                  <span className="state-ledger__previous">
                    ← {transition.previous_segment_id}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
