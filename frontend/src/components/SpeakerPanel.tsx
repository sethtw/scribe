/**
 * Speaker management panel
 *
 * Displays detected speakers with colors, names, and sample counts.
 * Allows renaming speakers and shows enrolled vs auto-detected status.
 */

import { useState, useCallback } from 'react';
import { useSpeakerStore } from '../store/speakerStore';
import type { SpeakerProfile } from '../store/speakerStore';

interface SpeakerPanelProps {
  onRenameSpeaker?: (speakerId: string, name: string) => void;
  onEnrollClick?: () => void;
  defaultExpanded?: boolean;
}

export function SpeakerPanel({
  onRenameSpeaker,
  onEnrollClick,
  defaultExpanded = true,
}: SpeakerPanelProps) {
  const speakers = useSpeakerStore((state) => state.speakers);
  const [expanded, setExpanded] = useState(defaultExpanded);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState('');

  const speakerList = Object.values(speakers).sort(
    (a, b) => a.speaker_id.localeCompare(b.speaker_id)
  );

  const startEditing = useCallback((speaker: SpeakerProfile) => {
    setEditingId(speaker.speaker_id);
    setEditName(speaker.name);
  }, []);

  const submitRename = useCallback(() => {
    if (editingId && editName.trim()) {
      // Optimistic local update; backend broadcast will confirm
      useSpeakerStore.getState().renameSpeaker(editingId, editName.trim());
      onRenameSpeaker?.(editingId, editName.trim());
    }
    setEditingId(null);
    setEditName('');
  }, [editingId, editName, onRenameSpeaker]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === 'Enter') submitRename();
      if (e.key === 'Escape') {
        setEditingId(null);
        setEditName('');
      }
    },
    [submitRename]
  );

  const formatDuration = (seconds: number) => {
    if (seconds < 60) return `${seconds.toFixed(0)}s`;
    return `${(seconds / 60).toFixed(1)}m`;
  };

  return (
    <div className="speaker-panel">
      <h2
        onClick={() => setExpanded(!expanded)}
        style={{ cursor: 'pointer', userSelect: 'none' }}
      >
        Speakers ({speakerList.length}) {expanded ? '▾' : '▸'}
      </h2>

      {expanded && (
        <div className="speaker-list">
          {speakerList.length === 0 ? (
            <p style={{ color: '#888', fontSize: '0.85em', margin: '8px 0' }}>
              No speakers detected yet. Start recording to detect speakers.
            </p>
          ) : (
            speakerList.map((speaker) => (
              <div
                key={speaker.speaker_id}
                className="speaker-item"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '6px 8px',
                  borderRadius: '4px',
                  marginBottom: '4px',
                  background: 'rgba(255,255,255,0.03)',
                }}
              >
                {/* Color dot */}
                <span
                  style={{
                    width: '12px',
                    height: '12px',
                    borderRadius: '50%',
                    backgroundColor: speaker.color,
                    flexShrink: 0,
                  }}
                />

                {/* Name (editable) */}
                {editingId === speaker.speaker_id ? (
                  <input
                    type="text"
                    value={editName}
                    onChange={(e) => setEditName(e.target.value)}
                    onBlur={submitRename}
                    onKeyDown={handleKeyDown}
                    autoFocus
                    style={{
                      flex: 1,
                      padding: '2px 4px',
                      fontSize: '0.85em',
                      background: '#333',
                      border: '1px solid #555',
                      borderRadius: '3px',
                      color: '#fff',
                    }}
                  />
                ) : (
                  <span
                    onClick={() => startEditing(speaker)}
                    style={{
                      flex: 1,
                      cursor: 'pointer',
                      fontSize: '0.85em',
                      fontWeight: speaker.enrolled ? 600 : 400,
                    }}
                    title="Click to rename"
                  >
                    {speaker.name}
                  </span>
                )}

                {/* Metadata */}
                <span
                  style={{
                    fontSize: '0.75em',
                    color: '#888',
                    whiteSpace: 'nowrap',
                  }}
                >
                  {speaker.sample_count}x &middot; {formatDuration(speaker.total_duration)}
                </span>

                {/* Enrolled indicator */}
                {speaker.enrolled && (
                  <span
                    title="Enrolled speaker"
                    style={{ fontSize: '0.7em', color: '#4A90D9' }}
                  >
                    ✓
                  </span>
                )}
              </div>
            ))
          )}

          {onEnrollClick && (
            <button
              onClick={onEnrollClick}
              style={{
                marginTop: '8px',
                padding: '6px 12px',
                fontSize: '0.8em',
                background: '#2a2a2a',
                border: '1px solid #444',
                borderRadius: '4px',
                color: '#ccc',
                cursor: 'pointer',
                width: '100%',
              }}
            >
              + Enroll Speaker
            </button>
          )}
        </div>
      )}
    </div>
  );
}
