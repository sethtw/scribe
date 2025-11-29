/**
 * TranscriptViewer Component - Live transcript display with speaker identification
 *
 * Design: "Story Stream" with Speaker Rail
 * - Flowing text stream (not blocky cards)
 * - Speaker rail with avatar/initial and vertical guide line
 * - Timestamps hidden by default, appear on hover
 * - Paper-like aesthetic with high readability
 */

import { useEffect, useRef, useState, useMemo } from 'react';
import { useTranscriptStore } from '../store/transcriptStore';
import type { AlignedSegment } from '../types/transcript';
import { useTypewriter } from '../hooks/useTypewriter';
import './TranscriptViewer.css';

/**
 * TypewriterText component - displays text with typewriter effect
 * Includes a blinking cursor (▋) at the end to mimic a word processor
 */
function TypewriterText({ text, enabled }: { text: string; enabled: boolean }) {
  const { displayText, isComplete } = useTypewriter(text, {
    enabled,
    speed: 30,
  });

  return (
    <>
      {displayText}
      {enabled && <span className="typing-cursor">{isComplete ? '▋' : '▋'}</span>}
    </>
  );
}

/**
 * Generate consistent color from speaker ID
 */
function getSpeakerColor(speakerId: string): string {
  const colors = [
    '#4A90D9', // blue
    '#7B68EE', // purple
    '#20B2AA', // teal
    '#F4A460', // sandy brown
    '#DC143C', // crimson
    '#32CD32', // lime green
    '#FF6347', // tomato
    '#9370DB', // medium purple
  ];

  let hash = 0;
  for (let i = 0; i < speakerId.length; i++) {
    hash = speakerId.charCodeAt(i) + ((hash << 5) - hash);
  }
  return colors[Math.abs(hash) % colors.length];
}

/**
 * Get speaker initial for avatar
 */
function getSpeakerInitial(speakerId: string, speakerMap: Record<string, string>): string {
  const name = speakerMap[speakerId] || speakerId;
  // If it's a mapped name, use first letter; if speaker_0 format, use number
  if (speakerMap[speakerId]) {
    return name.charAt(0).toUpperCase();
  }
  const match = speakerId.match(/\d+/);
  return match ? match[0] : '?';
}

/**
 * Format timestamp as MM:SS
 */
function formatTimestamp(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

/**
 * Group consecutive segments by speaker into "monologue" blocks
 */
interface MonologueBlock {
  speakerId: string;
  segments: AlignedSegment[];
  startTime: number;
  hasInterim: boolean;
}

function groupByMonologue(segments: AlignedSegment[]): MonologueBlock[] {
  if (segments.length === 0) return [];

  const blocks: MonologueBlock[] = [];
  let currentBlock: MonologueBlock | null = null;

  for (const segment of segments) {
    if (!currentBlock || currentBlock.speakerId !== segment.speaker_id) {
      // Start new block
      currentBlock = {
        speakerId: segment.speaker_id,
        segments: [segment],
        startTime: segment.start,
        hasInterim: !segment.is_final,
      };
      blocks.push(currentBlock);
    } else {
      // Add to current block
      currentBlock.segments.push(segment);
      if (!segment.is_final) {
        currentBlock.hasInterim = true;
      }
    }
  }

  return blocks;
}

const SCROLL_BOTTOM_THRESHOLD = 50;

export function TranscriptViewer() {
  const { confirmedSegments, interimSegment, speakerMap, isConnected, updateSpeakerName } = useTranscriptStore();
  const scrollRef = useRef<HTMLDivElement>(null);
  const [editingSpeaker, setEditingSpeaker] = useState<string | null>(null);
  const [editingName, setEditingName] = useState('');
  const [isScrollLocked, setIsScrollLocked] = useState(false);

  // Combine confirmed and interim for display
  const allSegments = useMemo(() => {
    return interimSegment
      ? [...confirmedSegments, interimSegment]
      : confirmedSegments;
  }, [confirmedSegments, interimSegment]);

  // Group into monologue blocks
  const monologueBlocks = useMemo(() => groupByMonologue(allSegments), [allSegments]);

  // Check if scroll is at bottom
  const isAtBottom = (element: HTMLDivElement): boolean => {
    const { scrollTop, scrollHeight, clientHeight } = element;
    return scrollHeight - scrollTop - clientHeight < SCROLL_BOTTOM_THRESHOLD;
  };

  const handleScroll = () => {
    if (scrollRef.current) {
      setIsScrollLocked(!isAtBottom(scrollRef.current));
    }
  };

  const handleJumpToLatest = () => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
      setIsScrollLocked(false);
    }
  };

  // Auto-scroll to bottom when new segments arrive
  useEffect(() => {
    if (scrollRef.current && !isScrollLocked) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [confirmedSegments, interimSegment, isScrollLocked]);

  const handleSpeakerClick = (speakerId: string) => {
    setEditingSpeaker(speakerId);
    setEditingName(speakerMap[speakerId] || speakerId);
  };

  const handleSpeakerNameSubmit = (speakerId: string) => {
    if (editingName.trim()) {
      updateSpeakerName(speakerId, editingName.trim());
    }
    setEditingSpeaker(null);
    setEditingName('');
  };

  const handleSpeakerNameKeyDown = (e: React.KeyboardEvent<HTMLInputElement>, speakerId: string) => {
    if (e.key === 'Enter') {
      handleSpeakerNameSubmit(speakerId);
    } else if (e.key === 'Escape') {
      setEditingSpeaker(null);
      setEditingName('');
    }
  };

  /**
   * Render a single monologue block with speaker rail
   */
  const renderMonologue = (block: MonologueBlock, blockIndex: number) => {
    const speakerColor = getSpeakerColor(block.speakerId);
    const speakerInitial = getSpeakerInitial(block.speakerId, speakerMap);
    const speakerName = speakerMap[block.speakerId] || block.speakerId;
    const isEditing = editingSpeaker === block.speakerId;
    const isLastBlock = blockIndex === monologueBlocks.length - 1;

    return (
      <div
        key={blockIndex}
        className={`monologue-block ${block.hasInterim ? 'has-interim' : ''}`}
        data-testid="transcript-segment"
        data-speaker={block.speakerId}
      >
        {/* Speaker Rail */}
        <div className="speaker-rail" style={{ '--speaker-color': speakerColor } as React.CSSProperties}>
          {/* Avatar */}
          <button
            className="speaker-avatar"
            onClick={() => handleSpeakerClick(block.speakerId)}
            title={`Click to rename ${speakerName}`}
            data-testid="speaker-name"
          >
            {speakerInitial}
          </button>

          {/* Vertical guide line */}
          <div className="speaker-guide-line" />
        </div>

        {/* Text content */}
        <div className="monologue-content">
          {/* Speaker name (editable) */}
          {isEditing ? (
            <input
              type="text"
              value={editingName}
              onChange={(e) => setEditingName(e.target.value)}
              onBlur={() => handleSpeakerNameSubmit(block.speakerId)}
              onKeyDown={(e) => handleSpeakerNameKeyDown(e, block.speakerId)}
              className="speaker-name-input"
              autoFocus
              data-testid="speaker-name-input"
            />
          ) : (
            <span
              className="speaker-label"
              style={{ color: speakerColor }}
              onClick={() => handleSpeakerClick(block.speakerId)}
            >
              {speakerName}
            </span>
          )}

          {/* Timestamp (appears on hover) */}
          <span className="hover-timestamp" data-testid="segment-timestamp">
            {formatTimestamp(block.startTime)}
          </span>

          {/* Flowing text stream */}
          <div className="text-stream" data-testid="segment-text">
            {block.segments.map((segment, segIndex) => {
              const isInterim = !segment.is_final;
              const isLastSegment = isLastBlock && segIndex === block.segments.length - 1;
              const isTentative = segment.stability === 'tentative';

              // Build class name: final/interim + optional tentative
              const classNames = [
                'text-span',
                isInterim ? 'interim' : 'final',
                isTentative ? 'tentative' : '',
              ].filter(Boolean).join(' ');

              return (
                <span
                  key={segIndex}
                  className={classNames}
                  data-interim={isInterim}
                  data-stability={segment.stability}
                >
                  {isInterim ? (
                    <TypewriterText text={segment.text} enabled={isLastSegment} />
                  ) : (
                    segment.text
                  )}
                  {' '}
                </span>
              );
            })}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="transcript-viewer" data-testid="transcript-viewer">
      {/* Header */}
      <div className="transcript-header">
        <h2>Transcript</h2>
        <div className="connection-status">
          <span
            className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}
            data-testid="connection-status"
          >
            {isConnected ? '● Live' : '○ Offline'}
          </span>
        </div>
      </div>

      {/* Main content area */}
      <div
        className="transcript-content"
        ref={scrollRef}
        data-testid="transcript-content"
        onScroll={handleScroll}
      >
        {monologueBlocks.length === 0 ? (
          <div className="transcript-placeholder" data-testid="transcript-placeholder">
            <div className="placeholder-content">
              <p className="placeholder-message">
                Your transcript will appear here as a flowing conversation.
              </p>
              <p className="placeholder-hint">
                Start recording to see real-time transcription with speaker identification.
              </p>
            </div>
          </div>
        ) : (
          <div className="story-stream">
            {monologueBlocks.map((block, index) => renderMonologue(block, index))}
          </div>
        )}
      </div>

      {/* Jump to latest button */}
      {isScrollLocked && monologueBlocks.length > 0 && (
        <button
          className="jump-to-latest"
          onClick={handleJumpToLatest}
          data-testid="jump-to-latest"
        >
          ⬇ Jump to Live
        </button>
      )}

      {/* Footer */}
      {allSegments.length > 0 && (
        <div className="transcript-footer" data-testid="transcript-footer">
          <span>{confirmedSegments.length} segments</span>
        </div>
      )}
    </div>
  );
}
