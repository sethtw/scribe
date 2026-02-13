/**
 * Batch upload component for audio file transcription.
 *
 * Provides UI for:
 * - File selection (drag-and-drop + file picker)
 * - Configuration (model, diarization, prompt)
 * - Upload with progress tracking
 * - Results display
 */

import React, { useState, useRef, useCallback } from 'react';
import { useBatchUpload } from '../hooks/useBatchUpload';
import './BatchUpload.css';

/**
 * Model size options for Whisper.
 */
const MODEL_OPTIONS = [
  { value: 'tiny', label: 'Tiny (fastest, least accurate)' },
  { value: 'base', label: 'Base (fast)' },
  { value: 'small', label: 'Small (balanced)' },
  { value: 'medium', label: 'Medium (slower, more accurate)' },
  { value: 'large-v2', label: 'Large-v2 (slowest, most accurate)' },
];

/**
 * Language options.
 */
const LANGUAGE_OPTIONS = [
  { value: 'en', label: 'English' },
  { value: 'es', label: 'Spanish' },
  { value: 'fr', label: 'French' },
  { value: 'de', label: 'German' },
  { value: 'it', label: 'Italian' },
  { value: 'pt', label: 'Portuguese' },
  { value: 'ja', label: 'Japanese' },
  { value: 'zh', label: 'Chinese' },
];

/**
 * Batch upload component.
 */
export function BatchUpload() {
  const { upload, cancel, status, progress, result, error, reset, statusDetail } = useBatchUpload();

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [modelSize, setModelSize] = useState('large-v2');
  const [enableVad, setEnableVad] = useState(true);
  const [enableDiarization, setEnableDiarization] = useState(true);
  const [initialPrompt, setInitialPrompt] = useState('');
  const [language, setLanguage] = useState('en');
  const [isDragging, setIsDragging] = useState(false);

  const fileInputRef = useRef<HTMLInputElement>(null);

  /**
   * Handle file selection from input.
   */
  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      setSelectedFile(files[0]);
    }
  }, []);

  /**
   * Handle drag over event.
   */
  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  /**
   * Handle drag leave event.
   */
  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  /**
   * Handle file drop.
   */
  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      setSelectedFile(files[0]);
    }
  }, []);

  /**
   * Trigger file input click.
   */
  const handleBrowseClick = useCallback(() => {
    fileInputRef.current?.click();
  }, []);

  /**
   * Handle upload button click.
   */
  const handleUpload = useCallback(async () => {
    if (!selectedFile) {
      return;
    }

    try {
      await upload(selectedFile, {
        model_size: modelSize,
        enable_vad: enableVad,
        enable_diarization: enableDiarization,
        initial_prompt: initialPrompt,
        language,
      });
    } catch (err) {
      // Error already handled in hook
      console.error('Upload failed:', err);
    }
  }, [selectedFile, modelSize, enableVad, enableDiarization, initialPrompt, language, upload]);

  /**
   * Handle reset button click.
   */
  const handleReset = useCallback(() => {
    setSelectedFile(null);
    reset();
  }, [reset]);

  /**
   * Format file size for display.
   */
  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  /**
   * Format duration for display.
   */
  const formatDuration = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="batch-upload">
      <h3>Batch Transcription</h3>

      {/* File Selection */}
      <div
        className={`upload-zone ${isDragging ? 'dragging' : ''} ${selectedFile ? 'has-file' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={handleBrowseClick}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept="audio/*,.wav,.mp3,.flac,.m4a,.ogg,.opus"
          onChange={handleFileSelect}
          style={{ display: 'none' }}
        />

        {selectedFile ? (
          <div className="file-info">
            <div className="file-icon">🎵</div>
            <div className="file-details">
              <div className="file-name">{selectedFile.name}</div>
              <div className="file-size">{formatFileSize(selectedFile.size)}</div>
            </div>
          </div>
        ) : (
          <div className="upload-prompt">
            <div className="upload-icon">📁</div>
            <div className="upload-text">
              <div>Drag and drop audio file here</div>
              <div className="upload-subtext">or click to browse</div>
            </div>
            <div className="supported-formats">
              Supported: WAV, MP3, FLAC, M4A, OGG, Opus
            </div>
          </div>
        )}
      </div>

      {/* Configuration Section */}
      {selectedFile && status === 'idle' && (
        <div className="config-section">
          <div className="config-row">
            <label htmlFor="model-size">Model:</label>
            <select
              id="model-size"
              value={modelSize}
              onChange={(e) => setModelSize(e.target.value)}
            >
              {MODEL_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          <div className="config-row">
            <label htmlFor="language">Language:</label>
            <select
              id="language"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              {LANGUAGE_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          <div className="config-row">
            <label>
              <input
                type="checkbox"
                checked={enableVad}
                onChange={(e) => setEnableVad(e.target.checked)}
              />
              Enable Voice Activity Detection
            </label>
          </div>

          <div className="config-row">
            <label>
              <input
                type="checkbox"
                checked={enableDiarization}
                onChange={(e) => setEnableDiarization(e.target.checked)}
              />
              Enable Speaker Diarization
            </label>
          </div>

          <div className="config-row">
            <label htmlFor="initial-prompt">Initial Prompt (optional):</label>
            <textarea
              id="initial-prompt"
              value={initialPrompt}
              onChange={(e) => setInitialPrompt(e.target.value)}
              placeholder="Enter context or vocabulary hints..."
              rows={3}
            />
          </div>

          <div className="upload-actions">
            <button
              className="upload-button"
              onClick={handleUpload}
              disabled={!selectedFile}
            >
              Start Transcription
            </button>
            <button className="reset-button" onClick={handleReset}>
              Clear
            </button>
          </div>
        </div>
      )}

      {/* Status Section */}
      {status !== 'idle' && (
        <div className="status-section">
          {status === 'uploading' && (
            <div className="status-uploading">
              <div className="status-label">Uploading...</div>
              <div className="upload-progress">
                <div
                  className="upload-progress-bar"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <div className="progress-text">{Math.round(progress)}%</div>
              <button className="cancel-button" onClick={cancel}>
                Cancel Upload
              </button>
            </div>
          )}

          {status === 'processing' && (
            <div className="status-processing">
              <div className="status-label">{statusDetail || 'Processing audio...'}</div>
              <div className="spinner" />
              <button className="cancel-button" onClick={cancel}>
                Cancel Processing
              </button>
            </div>
          )}

          {status === 'completed' && result && (
            <div className="status-completed">
              <div className="status-label">✓ Transcription Complete</div>
              <div className="result-summary">
                <div className="result-row">
                  <span className="result-label">Segments:</span>
                  <span className="result-value">{result.result?.length || 0}</span>
                </div>
                <div className="result-row">
                  <span className="result-label">Duration:</span>
                  <span className="result-value">
                    {result.audio_duration_seconds
                      ? formatDuration(result.audio_duration_seconds)
                      : 'N/A'}
                  </span>
                </div>
                <div className="result-row">
                  <span className="result-label">Processing Time:</span>
                  <span className="result-value">
                    {result.processing_time_seconds
                      ? `${result.processing_time_seconds.toFixed(2)}s`
                      : 'N/A'}
                  </span>
                </div>
                <div className="result-row">
                  <span className="result-label">RTF:</span>
                  <span className="result-value">
                    {result.rtf ? result.rtf.toFixed(3) : 'N/A'}
                  </span>
                </div>
              </div>
              <button className="reset-button" onClick={handleReset}>
                Upload Another File
              </button>
            </div>
          )}

          {status === 'error' && (
            <div className="status-error">
              <div className="status-label">✗ Upload Failed</div>
              <div className="error-message">{error}</div>
              <button className="reset-button" onClick={handleReset}>
                Try Again
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
