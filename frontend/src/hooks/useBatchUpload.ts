/**
 * Hook for batch audio file upload and transcription.
 *
 * Provides upload functionality with progress tracking and result handling.
 * Uses XMLHttpRequest for fine-grained progress monitoring.
 */

import { useState, useCallback, useRef, useEffect } from 'react';
import { useTranscriptStore } from '../store/transcriptStore';
import type { TranscriptSegment } from '../types/transcript';

/**
 * Batch upload status states.
 */
type UploadStatus = 'idle' | 'uploading' | 'processing' | 'completed' | 'error';

/**
 * Batch configuration for transcription.
 */
interface BatchConfig {
  model_size: string;
  enable_vad: boolean;
  enable_diarization: boolean;
  initial_prompt: string;
  language: string;
}

/**
 * Batch job result from backend.
 */
interface BatchJobResult {
  job_id: string;
  filename: string;
  status: string;
  config: BatchConfig;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  error_message: string | null;
  result: TranscriptSegment[] | null;
  audio_duration_seconds: number | null;
  processing_time_seconds: number | null;
  rtf: number | null;
}

/**
 * Hook return type.
 */
interface UseBatchUploadReturn {
  upload: (file: File, config: BatchConfig) => Promise<void>;
  cancel: () => void;
  status: UploadStatus;
  progress: number;
  result: BatchJobResult | null;
  error: string | null;
  reset: () => void;
  statusDetail: string;
}

/**
 * Backend URL from environment.
 * Converts WebSocket URLs (ws://, wss://) to HTTP URLs (http://, https://)
 */
const getHttpUrl = (): string => {
  const wsUrl = import.meta.env.VITE_BACKEND_URL || 'ws://localhost:8000';
  return wsUrl.replace(/^ws:\/\//, 'http://').replace(/^wss:\/\//, 'https://');
};

const BACKEND_URL = getHttpUrl();

/**
 * Custom hook for batch file upload and transcription.
 *
 * @returns Upload function, status, progress, result, and error state
 *
 * @example
 * ```tsx
 * const { upload, status, progress, result, error } = useBatchUpload();
 *
 * const handleUpload = async (file: File) => {
 *   await upload(file, {
 *     model_size: 'large-v2',
 *     enable_vad: true,
 *     enable_diarization: true,
 *     initial_prompt: '',
 *     language: 'en',
 *   });
 * };
 * ```
 */
export function useBatchUpload(): UseBatchUploadReturn {
  const [status, setStatus] = useState<UploadStatus>('idle');
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<BatchJobResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [statusDetail, setStatusDetail] = useState<string>('');

  // Use refs for mutable values that callbacks need synchronously
  const xhrRef = useRef<XMLHttpRequest | null>(null);
  const jobIdRef = useRef<string | null>(null);
  const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const { addFinalSegment } = useTranscriptStore();

  // Clean up polling interval and XHR on unmount
  useEffect(() => {
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
        pollIntervalRef.current = null;
      }
      if (xhrRef.current) {
        xhrRef.current.abort();
        xhrRef.current = null;
      }
    };
  }, []);

  /**
   * Stop polling if active.
   */
  const stopPolling = useCallback(() => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = null;
    }
  }, []);

  /**
   * Poll job status until completion or failure.
   */
  const pollJobStatus = useCallback((
    jobId: string,
    resolve: () => void,
    reject: (err: Error) => void
  ) => {
    // Clear any existing poll
    stopPolling();

    pollIntervalRef.current = setInterval(async () => {
      try {
        const response = await fetch(`${BACKEND_URL}/api/batch/jobs/${jobId}`);
        if (!response.ok) {
          stopPolling();
          setStatus('error');
          setError('Failed to fetch job status');
          reject(new Error('Failed to fetch job status'));
          return;
        }

        const jobResult: BatchJobResult = await response.json();
        setResult(jobResult);

        // Update status detail based on backend status
        if (jobResult.status === 'loading_audio') {
          setStatusDetail('Loading audio file...');
        } else if (jobResult.status === 'loading_model') {
          setStatusDetail('Loading model...');
        } else if (jobResult.status === 'transcribing') {
          setStatusDetail('Transcribing audio...');
        } else if (jobResult.status === 'processing') {
          setStatusDetail('Processing...');
        }

        if (jobResult.status === 'completed') {
          stopPolling();
          setStatus('completed');
          setProgress(100);

          // Integrate result into transcript store
          if (jobResult.result) {
            jobResult.result.forEach((segment) => {
              addFinalSegment(segment);
            });
          }

          resolve();
        } else if (jobResult.status === 'failed') {
          stopPolling();
          setStatus('error');
          setError(jobResult.error_message || 'Transcription failed');
          reject(new Error(jobResult.error_message || 'Transcription failed'));
        } else {
          // Still processing - update progress estimate
          setProgress(50 + Math.random() * 25); // Simulate progress
        }
      } catch (err) {
        stopPolling();
        setStatus('error');
        setError('Error polling job status');
        reject(err as Error);
      }
    }, 2000); // Poll every 2 seconds
  }, [addFinalSegment, stopPolling]);

  /**
   * Upload file and process transcription.
   */
  const upload = useCallback(async (file: File, config: BatchConfig): Promise<void> => {
    // Reset state
    setStatus('uploading');
    setProgress(0);
    setError(null);
    setResult(null);
    setStatusDetail('');

    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhrRef.current = xhr;

      // Track upload progress
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
          const uploadProgress = (e.loaded / e.total) * 50; // Upload is first 50%
          setProgress(uploadProgress);
        }
      });

      // Handle completion
      xhr.addEventListener('load', () => {
        if (xhr.status === 200 || xhr.status === 202) {
          try {
            const jobResult: BatchJobResult = JSON.parse(xhr.responseText);
            jobIdRef.current = jobResult.job_id;

            // Backend now returns immediately with queued/processing status
            // Start polling for completion
            setStatus('processing');
            setProgress(50);
            setResult(jobResult);

            // Poll for job completion
            pollJobStatus(jobResult.job_id, resolve, reject);
          } catch (err) {
            setStatus('error');
            setError('Failed to parse server response');
            reject(err);
          }
        } else {
          // HTTP error
          let errorMessage = 'Upload failed';
          try {
            const errorData = JSON.parse(xhr.responseText);
            errorMessage = errorData.detail || errorMessage;
          } catch {
            // Use default message
          }

          setStatus('error');
          setError(errorMessage);
          reject(new Error(errorMessage));
        }
      });

      // Handle network errors
      xhr.addEventListener('error', () => {
        setStatus('error');
        setError('Network error during upload');
        reject(new Error('Network error'));
      });

      // Handle abort
      xhr.addEventListener('abort', () => {
        setStatus('error');
        setError('Upload cancelled');
        reject(new Error('Upload cancelled'));
      });

      // Build form data
      const formData = new FormData();
      formData.append('file', file);
      formData.append('model_size', config.model_size);
      formData.append('enable_vad', config.enable_vad.toString());
      formData.append('enable_diarization', config.enable_diarization.toString());
      formData.append('initial_prompt', config.initial_prompt);
      formData.append('language', config.language);

      // Send request
      const url = `${BACKEND_URL}/api/batch/transcribe`;
      xhr.open('POST', url);
      xhr.send(formData);
    }).finally(() => {
      // Clear XHR reference when done
      xhrRef.current = null;
    });
  }, [pollJobStatus]);

  /**
   * Cancel the current upload/processing.
   */
  const cancel = useCallback(async () => {
    // Stop polling first
    stopPolling();

    // Abort ongoing HTTP request (read directly from ref, no stale closure)
    if (xhrRef.current) {
      xhrRef.current.abort();
      xhrRef.current = null;
    }

    // Cancel backend processing if job was created
    const jobId = jobIdRef.current;
    if (jobId) {
      try {
        const url = `${BACKEND_URL}/api/batch/jobs/${jobId}`;
        await fetch(url, { method: 'DELETE' });
      } catch (err) {
        console.error('Failed to cancel job on backend:', err);
      }
      jobIdRef.current = null;
    }

    setStatus('idle');
    setProgress(0);
    setError('Upload cancelled');
  }, [stopPolling]);

  /**
   * Reset hook state to idle.
   */
  const reset = useCallback(() => {
    stopPolling();
    setStatus('idle');
    setProgress(0);
    setResult(null);
    setError(null);
    setStatusDetail('');
    xhrRef.current = null;
    jobIdRef.current = null;
  }, [stopPolling]);

  return {
    upload,
    cancel,
    status,
    progress,
    result,
    error,
    reset,
    statusDetail,
  };
}
