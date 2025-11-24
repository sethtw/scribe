/**
 * TranscriptViewer Component - Live transcript display with speaker identification
 */

import { useEffect, useRef, useState } from 'react';
import { useTranscriptStore } from '../store/transcriptStore';
import type { AlignedSegment } from '../types/transcript';

/**
 * Generate consistent color from speaker ID
 */
function getSpeakerColor(speakerId: string): string {
  const colors = [
    '#e94560', // red (accent)
    '#2ecc71', // green (success)
    '#3498db', // blue
    '#f39c12', // orange
    '#9b59b6', // purple
    '#1abc9c', // teal
    '#e74c3c', // bright red
    '#16a085', // dark teal
  ];

  // Hash speaker ID to get consistent color index
  let hash = 0;
  for (let i = 0; i < speakerId.length; i++) {
    hash = speakerId.charCodeAt(i) + ((hash << 5) - hash);
  }
  const index = Math.abs(hash) % colors.length;

  return colors[index];
}

/**
 * Format timestamp as MM:SS
 */
function formatTimestamp(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

export function TranscriptViewer() {
  const { segments, speakerMap, isConnected } = useTranscriptStore();
  const scrollRef = useRef<HTMLDivElement>(null);
  const [editingSpeaker, setEditingSpeaker] = useState<string | null>(null);
  const [editingName, setEditingName] = useState('');
  const { updateSpeakerName } = useTranscriptStore();

  // Auto-scroll to bottom when new segments arrive
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [segments]);

  const handleSpeakerClick = (speakerId: string) => {
    setEditingSpeaker(speakerId);
    setEditingName(speakerMap[speakerId] || speakerId);
  };

  const handleSpeakerNameChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setEditingName(e.target.value);
  };

  const handleSpeakerNameSubmit = (speakerId: string) => {
    if (editingName.trim()) {
      updateSpeakerName(speakerId, editingName.trim());
    }
    setEditingSpeaker(null);
    setEditingName('');
  };

  const handleSpeakerNameKeyDown = (
    e: React.KeyboardEvent<HTMLInputElement>,
    speakerId: string
  ) => {
    if (e.key === 'Enter') {
      handleSpeakerNameSubmit(speakerId);
    } else if (e.key === 'Escape') {
      setEditingSpeaker(null);
      setEditingName('');
    }
  };

  const renderSegment = (segment: AlignedSegment, index: number) => {
    const speakerName = speakerMap[segment.speaker_id] || segment.speaker_id;
    const speakerColor = getSpeakerColor(segment.speaker_id);
    const isEditing = editingSpeaker === segment.speaker_id;

    return (
      <div
        key={index}
        className="transcript-segment"
        data-testid="transcript-segment"
      >
        <div className="segment-header">
          {isEditing ? (
            <input
              type="text"
              value={editingName}
              onChange={handleSpeakerNameChange}
              onBlur={() => handleSpeakerNameSubmit(segment.speaker_id)}
              onKeyDown={(e) => handleSpeakerNameKeyDown(e, segment.speaker_id)}
              className="speaker-name-input"
              style={{ borderColor: speakerColor }}
              autoFocus
              data-testid="speaker-name-input"
            />
          ) : (
            <button
              className="speaker-name"
              style={{ color: speakerColor }}
              onClick={() => handleSpeakerClick(segment.speaker_id)}
              title="Click to rename speaker"
              data-testid="speaker-name"
            >
              {speakerName}
            </button>
          )}

          <span className="timestamp" data-testid="segment-timestamp">
            {formatTimestamp(segment.start)}
          </span>
        </div>

        <div className="segment-text" data-testid="segment-text">
          {segment.text}
        </div>

        {segment.confidence < 0.8 && (
          <div className="confidence-warning" data-testid="confidence-warning">
            Low confidence ({Math.round(segment.confidence * 100)}%)
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="transcript-viewer" data-testid="transcript-viewer">
      <div className="transcript-header">
        <h2>Transcript</h2>
        <div className="connection-status">
          <span
            className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}
            data-testid="connection-status"
          >
            {isConnected ? '● Connected' : '○ Disconnected'}
          </span>
        </div>
      </div>

      <div className="transcript-content" ref={scrollRef} data-testid="transcript-content">
        {segments.length === 0 ? (
          <div
            className="transcript-placeholder"
            data-testid="transcript-placeholder"
          >
            <div className="placeholder-content">
              <p className="placeholder-message">
                Transcripts will appear here during live sessions.
              </p>
              <p className="placeholder-hint">
                Start recording to see real-time transcription with speaker
                identification.
              </p>
            </div>
          </div>
        ) : (
          segments.map((segment, index) => renderSegment(segment, index))
        )}
      </div>

      {segments.length > 0 && (
        <div className="transcript-footer" data-testid="transcript-footer">
          <span>{segments.length} segments</span>
        </div>
      )}
    </div>
  );
}
