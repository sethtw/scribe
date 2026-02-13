/**
 * Tests for BatchUpload component.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BatchUpload } from './BatchUpload';
import * as useBatchUploadModule from '../hooks/useBatchUpload';

// Mock the useBatchUpload hook
vi.mock('../hooks/useBatchUpload');

describe('BatchUpload', () => {
  const mockUpload = vi.fn();
  const mockReset = vi.fn();
  const mockCancel = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();

    // Default mock implementation
    vi.mocked(useBatchUploadModule.useBatchUpload).mockReturnValue({
      upload: mockUpload,
      cancel: mockCancel,
      status: 'idle',
      progress: 0,
      result: null,
      error: null,
      reset: mockReset,
      statusDetail: '',
    });
  });

  it('renders upload zone when idle', () => {
    render(<BatchUpload />);

    expect(screen.getByText(/Drag and drop audio file here/i)).toBeInTheDocument();
    expect(screen.getByText(/or click to browse/i)).toBeInTheDocument();
    expect(screen.getByText(/Supported: WAV, MP3, FLAC, M4A, OGG, Opus/i)).toBeInTheDocument();
  });

  it('shows file info after file selection', () => {
    const { container } = render(<BatchUpload />);

    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    expect(screen.getByText('test.wav')).toBeInTheDocument();
  });

  it('shows configuration options when file is selected', () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    // Configuration should appear
    expect(screen.getByText(/Model:/i)).toBeInTheDocument();
    expect(screen.getByText(/Language:/i)).toBeInTheDocument();
    expect(screen.getByText(/Enable Voice Activity Detection/i)).toBeInTheDocument();
    expect(screen.getByText(/Enable Speaker Diarization/i)).toBeInTheDocument();
    expect(screen.getByText(/Initial Prompt/i)).toBeInTheDocument();
  });

  it('shows upload button when file is selected', () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    expect(screen.getByText(/Start Transcription/i)).toBeInTheDocument();
  });

  it('calls upload with correct config when button clicked', async () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    // Click upload button
    const uploadButton = screen.getByText(/Start Transcription/i);
    fireEvent.click(uploadButton);

    await waitFor(() => {
      expect(mockUpload).toHaveBeenCalledWith(file, {
        model_size: 'large-v2',
        enable_vad: true,
        enable_diarization: true,
        initial_prompt: '',
        language: 'en',
      });
    });
  });

  it('shows progress when uploading', () => {
    vi.mocked(useBatchUploadModule.useBatchUpload).mockReturnValue({
      upload: mockUpload,
      cancel: mockCancel,
      status: 'uploading',
      progress: 50,
      result: null,
      error: null,
      reset: mockReset,
      statusDetail: '',
    });

    render(<BatchUpload />);

    expect(screen.getByText(/Uploading.../i)).toBeInTheDocument();
    expect(screen.getByText('50%')).toBeInTheDocument();
  });

  it('shows processing status', () => {
    vi.mocked(useBatchUploadModule.useBatchUpload).mockReturnValue({
      upload: mockUpload,
      cancel: mockCancel,
      status: 'processing',
      progress: 75,
      result: null,
      error: null,
      reset: mockReset,
      statusDetail: '',
    });

    render(<BatchUpload />);

    expect(screen.getByText(/Processing audio.../i)).toBeInTheDocument();
  });

  it('shows completion status with results', () => {
    const mockResult = {
      job_id: 'test-job-id',
      filename: 'test.wav',
      status: 'completed',
      config: {
        model_size: 'large-v2',
        enable_vad: true,
        enable_diarization: true,
        initial_prompt: '',
        language: 'en',
      },
      created_at: '2024-01-01T00:00:00Z',
      started_at: '2024-01-01T00:00:01Z',
      completed_at: '2024-01-01T00:00:10Z',
      error_message: null,
      result: [
        {
          text: 'Hello world',
          speaker_id: 'SPEAKER_00',
          start_time: 0,
          end_time: 1,
          is_final: true,
          confidence: 0.95,
        },
      ],
      audio_duration_seconds: 10,
      processing_time_seconds: 3.5,
      rtf: 0.35,
    };

    vi.mocked(useBatchUploadModule.useBatchUpload).mockReturnValue({
      upload: mockUpload,
      cancel: mockCancel,
      status: 'completed',
      progress: 100,
      result: mockResult,
      error: null,
      reset: mockReset,
      statusDetail: '',
    });

    render(<BatchUpload />);

    expect(screen.getByText(/Transcription Complete/i)).toBeInTheDocument();
    expect(screen.getByText(/Segments:/i)).toBeInTheDocument();
    expect(screen.getByText('1')).toBeInTheDocument();
    expect(screen.getByText(/Duration:/i)).toBeInTheDocument();
    expect(screen.getByText(/Processing Time:/i)).toBeInTheDocument();
    expect(screen.getByText('3.50s')).toBeInTheDocument();
    expect(screen.getByText(/RTF:/i)).toBeInTheDocument();
    expect(screen.getByText('0.350')).toBeInTheDocument();
  });

  it('shows error status when upload fails', () => {
    vi.mocked(useBatchUploadModule.useBatchUpload).mockReturnValue({
      upload: mockUpload,
      cancel: mockCancel,
      status: 'error',
      progress: 0,
      result: null,
      error: 'Network error during upload',
      reset: mockReset,
      statusDetail: '',
    });

    render(<BatchUpload />);

    expect(screen.getByText(/Upload Failed/i)).toBeInTheDocument();
    expect(screen.getByText('Network error during upload')).toBeInTheDocument();
  });

  it('calls reset when clear button clicked', () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    // Click clear button
    const clearButton = screen.getByText(/Clear/i);
    fireEvent.click(clearButton);

    expect(mockReset).toHaveBeenCalled();
  });

  it('allows changing model size', () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    // Change model size
    const modelSelect = screen.getByLabelText(/Model:/i) as HTMLSelectElement;
    fireEvent.change(modelSelect, { target: { value: 'small' } });

    expect(modelSelect.value).toBe('small');
  });

  it('allows toggling VAD', () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    // Toggle VAD
    const vadCheckbox = screen.getByLabelText(/Enable Voice Activity Detection/i) as HTMLInputElement;
    fireEvent.click(vadCheckbox);

    expect(vadCheckbox.checked).toBe(false);
  });

  it('allows entering initial prompt', () => {
    const { container } = render(<BatchUpload />);

    // Select a file
    const file = new File(['audio content'], 'test.wav', { type: 'audio/wav' });
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    // Enter prompt
    const promptTextarea = screen.getByLabelText(/Initial Prompt/i) as HTMLTextAreaElement;
    fireEvent.change(promptTextarea, { target: { value: 'Test prompt' } });

    expect(promptTextarea.value).toBe('Test prompt');
  });
});
