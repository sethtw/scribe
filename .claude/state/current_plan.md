# Implementation Plan: Batch Audio Transcription Tool

> Created by `/architect` on 2026-02-08. Execute with `/implement --planned`.

## Summary

Build a **separate batch transcription tool** alongside the existing real-time streaming system. Accept audio file uploads (drag-and-drop/file picker), process using **best Whisper model** (`large-v2` or `medium`) with 30-second context windows for maximum quality, with optional speaker diarization. Prioritizes **quality over speed**, reusing 90% of backend code.

**Design**: Parallel feature (not replacing streaming) with new API endpoint + minimal frontend UI.

---

## Complexity Assessment

| Factor | Rating | Notes |
|--------|--------|-------|
| Files affected | Medium | 8-10 files (4 new backend, 4 new frontend, 6 modified) |
| Systems touched | Medium | Backend API + Frontend UI |
| Integration complexity | Low-Medium | Reuses existing pipeline components |
| Risk level | Low | Isolated feature, no streaming changes |
| Testing scope | Medium | New endpoints + UI + integration |

---

## Files to Create

### Backend (4 files)

1. **`backend/src/batch_api.py`** (200-250 lines)
   - FastAPI router with file upload
   - Endpoints: `POST /api/batch/transcribe`, `GET /api/batch/jobs/{id}`, `DELETE /api/batch/jobs/{id}`

2. **`backend/src/batch_types.py`** (100-150 lines)
   - `BatchConfig` dataclass (frozen)
   - `BatchJob` dataclass (job state)
   - `BatchJobStatus` dataclass (polling)

3. **`backend/tests/test_batch_api.py`** (150-200 lines)
   - Upload tests (success, invalid file)
   - Status retrieval tests
   - Job deletion tests

4. **`backend/tests/test_batch_quality.py`** (100-150 lines)
   - Quality benchmarks (large-v2 vs medium)
   - WER/DER measurements

### Frontend (4 files)

1. **`frontend/src/components/BatchUpload.tsx`** (200-250 lines)
   - File upload zone (drag-and-drop)
   - Configuration UI (model, diarization)
   - Status display (uploading/processing/complete/error)

2. **`frontend/src/components/BatchUpload.css`** (80-100 lines)
   - Styles matching existing components
   - Upload zone, progress indicators

3. **`frontend/src/hooks/useBatchUpload.ts`** (150-200 lines)
   - File upload with progress tracking
   - Job polling logic
   - Transcript store integration

4. **`frontend/src/components/BatchUpload.test.tsx`** (100-150 lines)
   - Component rendering tests
   - File selection tests
   - Status display tests

---

## Files to Modify

### Backend (3 files)

1. **`backend/src/websocket_server.py`** (+3-5 lines)
   - Import batch_router
   - Register with app.include_router()

2. **`backend/src/types.py`** (+10-15 lines, optional)
   - Add export_format field to AlignedSegment

3. **`backend/requirements.txt`** (+1 line if needed)
   - Check for python-multipart, add if missing

### Frontend (2 files)

1. **`frontend/src/App.tsx`** (+5-10 lines)
   - Import BatchUpload
   - Add <BatchUpload /> after AudioCapture

2. **`frontend/src/App.css`** (+15-20 lines)
   - Ensure .control-section spacing

---

## Implementation Steps

### Step 1: Backend Types

**File**: `backend/src/batch_types.py`

Create frozen dataclasses following `src/types.py` pattern:

```python
from dataclasses import dataclass
from typing import List, Literal, Optional
from datetime import datetime
from src.types import AlignedSegment

@dataclass(frozen=True)
class BatchConfig:
    """Configuration for batch transcription - optimized for quality."""
    model_size: str = "large-v2"
    device: str = "auto"
    compute_type: str = "int8"
    enable_vad: bool = True
    enable_diarization: bool = True
    merge_segments: bool = True
    initial_prompt: str = ""
    language: str = "en"

    def __post_init__(self):
        valid_models = ["tiny", "base", "small", "medium", "large-v2", "base.en", "small.en"]
        if self.model_size not in valid_models:
            raise ValueError(f"Invalid model: {self.model_size}")

@dataclass(frozen=True)
class BatchJob:
    """Represents a batch transcription job with state."""
    job_id: str
    filename: str
    status: Literal["queued", "processing", "completed", "failed"]
    config: BatchConfig
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result: Optional[List[AlignedSegment]] = None
    audio_duration_seconds: Optional[float] = None
    processing_time_seconds: Optional[float] = None
    rtf: Optional[float] = None

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "filename": self.filename,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error_message": self.error_message,
            "result": [seg.to_dict() for seg in self.result] if self.result else None,
            "audio_duration_seconds": self.audio_duration_seconds,
            "processing_time_seconds": self.processing_time_seconds,
            "rtf": self.rtf,
        }
```

---

### Step 2: Backend API

**File**: `backend/src/batch_api.py`

Create FastAPI router reusing InferencePipeline:

```python
import logging
import time
import uuid
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Dict
from datetime import datetime

from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse

from src.pipeline import InferencePipeline
from src.batch_types import BatchJob, BatchConfig
from src.types import PipelineConfig

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/batch", tags=["batch"])

# In-memory job storage
jobs: Dict[str, BatchJob] = {}

@router.post("/transcribe")
async def transcribe_file(
    file: UploadFile = File(...),
    model_size: str = Form("large-v2"),
    enable_diarization: bool = Form(True),
    initial_prompt: str = Form(""),
) -> JSONResponse:
    """Upload audio file for batch transcription."""

    # Validate file
    if not file.filename:
        raise HTTPException(400, "No filename")

    valid_exts = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
    if Path(file.filename).suffix.lower() not in valid_exts:
        raise HTTPException(400, f"Unsupported format")

    # Create job
    job_id = str(uuid.uuid4())
    config = BatchConfig(model_size=model_size, enable_diarization=enable_diarization, initial_prompt=initial_prompt)
    job = BatchJob(job_id=job_id, filename=file.filename, status="queued", config=config, created_at=datetime.now())
    jobs[job_id] = job

    # Save temp file
    with NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp:
        content = await file.read()
        temp.write(content)
        temp_path = temp.name

    logger.info(f"Job {job_id}: Processing {file.filename}")

    try:
        # Update to processing
        jobs[job_id] = BatchJob(**{**job.__dict__, "status": "processing", "started_at": datetime.now()})

        # Initialize pipeline
        pipeline = InferencePipeline(
            enable_vad=config.enable_vad,
            enable_diarization=config.enable_diarization,
            enable_telemetry=False,
        )

        # Configure for quality
        pipeline.configure(PipelineConfig(
            model_size=config.model_size,
            device="auto",
            compute_type=config.compute_type,
            inference_mode="batch_30s",
        ))

        # Process
        start = time.time()
        results = pipeline.process_audio_file(temp_path, config.initial_prompt, config.merge_segments)
        duration = time.time() - start

        audio_dur = results[-1].end if results else 0.0
        rtf = duration / audio_dur if audio_dur > 0 else 0.0

        # Update with results
        jobs[job_id] = BatchJob(**{**job.__dict__, "status": "completed", "completed_at": datetime.now(),
                                    "result": results, "audio_duration_seconds": audio_dur,
                                    "processing_time_seconds": duration, "rtf": rtf})

        logger.info(f"Job {job_id}: Complete ({duration:.2f}s, RTF={rtf:.3f})")

    except Exception as e:
        logger.error(f"Job {job_id}: Failed - {e}")
        jobs[job_id] = BatchJob(**{**job.__dict__, "status": "failed", "completed_at": datetime.now(), "error_message": str(e)})
        raise HTTPException(500, f"Failed: {e}")
    finally:
        Path(temp_path).unlink(missing_ok=True)

    return JSONResponse({"job_id": job_id, "status": "completed"})

@router.get("/jobs/{job_id}")
async def get_job(job_id: str) -> JSONResponse:
    """Get job status and results."""
    if job_id not in jobs:
        raise HTTPException(404, f"Job not found: {job_id}")
    return JSONResponse(jobs[job_id].to_dict())

@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str) -> JSONResponse:
    """Delete job and free memory."""
    if job_id not in jobs:
        raise HTTPException(404, f"Job not found")
    del jobs[job_id]
    return JSONResponse({"message": "Deleted"})
```

**Pattern**: Follow `websocket_server.py` FastAPI patterns

---

### Step 3: Register Routes

**File**: `backend/src/websocket_server.py`

Add import and registration:

```python
# At top with imports
from src.batch_api import router as batch_router

# After health endpoint
app.include_router(batch_router)
```

---

### Step 4: Frontend Hook

**File**: `frontend/src/hooks/useBatchUpload.ts`

Create upload hook with progress tracking:

```typescript
import { useState, useCallback } from 'react';
import { useTranscriptStore } from '../store/transcriptStore';
import type { AlignedSegment } from '../types/transcript';

interface UploadParams {
  file: File;
  modelSize: string;
  enableDiarization: boolean;
  initialPrompt: string;
}

interface BatchResult {
  job_id: string;
  audio_duration_seconds: number;
  processing_time_seconds: number;
  rtf: number;
  result: AlignedSegment[];
}

type Status = 'idle' | 'uploading' | 'processing' | 'completed' | 'error';

export const useBatchUpload = () => {
  const [status, setStatus] = useState<Status>('idle');
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<BatchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const transcriptStore = useTranscriptStore();

  const upload = useCallback(async (params: UploadParams) => {
    try {
      setStatus('uploading');
      setError(null);
      setProgress(0);

      const formData = new FormData();
      formData.append('file', params.file);
      formData.append('model_size', params.modelSize);
      formData.append('enable_diarization', String(params.enableDiarization));
      formData.append('initial_prompt', params.initialPrompt);

      const xhr = new XMLHttpRequest();
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
          setProgress(Math.round((e.loaded / e.total) * 100));
        }
      });

      const response = await new Promise<any>((resolve, reject) => {
        xhr.onload = () => {
          if (xhr.status === 200) resolve(JSON.parse(xhr.responseText));
          else reject(new Error(xhr.responseText || 'Upload failed'));
        };
        xhr.onerror = () => reject(new Error('Network error'));

        const url = (import.meta.env.VITE_BACKEND_URL || 'ws://localhost:8000').replace('ws://', 'http://');
        xhr.open('POST', `${url}/api/batch/transcribe`);
        xhr.send(formData);
      });

      setStatus('processing');

      const jobId = response.job_id;
      const url = (import.meta.env.VITE_BACKEND_URL || 'ws://localhost:8000').replace('ws://', 'http://');
      const jobResp = await fetch(`${url}/api/batch/jobs/${jobId}`);

      if (!jobResp.ok) throw new Error('Job fetch failed');
      const jobData = await jobResp.json();

      if (jobData.status === 'failed') throw new Error(jobData.error_message || 'Failed');

      transcriptStore.clearTranscript();
      jobData.result.forEach((seg: AlignedSegment) => transcriptStore.addFinalSegment(seg));

      setResult(jobData);
      setStatus('completed');

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
      setStatus('error');
    }
  }, [transcriptStore]);

  const reset = useCallback(() => {
    setStatus('idle');
    setProgress(0);
    setResult(null);
    setError(null);
  }, []);

  return { upload, status, progress, result, error, reset };
};
```

**Pattern**: Follow `useWebSocket.ts` patterns

---

### Step 5: Frontend Component

**File**: `frontend/src/components/BatchUpload.tsx`

Create upload UI component (200 lines - see full code in architectural plan above, section "Step 4: Frontend File Upload Component")

Key sections:
1. File selection (drag-and-drop + file picker)
2. Configuration (model, diarization, prompt)
3. Upload button
4. Progress/status display
5. Results summary

**Pattern**: Follow `AudioCapture.tsx` structure

---

### Step 6: Frontend Styles

**File**: `frontend/src/components/BatchUpload.css`

Create styles using existing CSS variables (80 lines - see full CSS in architectural plan above, section "Step 6: Frontend Styling")

Key classes:
- `.batch-upload` - Container
- `.upload-zone` - Drag-and-drop area
- `.config-section` - Configuration form
- `.status-section` - Progress indicators

**Pattern**: Use variables from `App.css`

---

### Step 7: Integrate Component

**File**: `frontend/src/App.tsx`

Add import and component:

```typescript
// Add import
import { BatchUpload } from './components/BatchUpload';

// Add in controls column (after AudioCapture)
<section className="control-section">
  <AudioCapture />
</section>

<section className="control-section">
  <BatchUpload />
</section>
```

---

### Step 8: Backend Tests

**File**: `backend/tests/test_batch_api.py`

Create API tests:

```python
import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from src.websocket_server import app

client = TestClient(app)

@pytest.fixture
def sample_audio():
    return Path("backend/test_audio/sample.wav")

def test_upload_success(sample_audio):
    with open(sample_audio, "rb") as f:
        resp = client.post("/api/batch/transcribe",
                          files={"file": ("sample.wav", f, "audio/wav")},
                          data={"model_size": "base.en"})
    assert resp.status_code == 200
    assert "job_id" in resp.json()

def test_upload_invalid_format():
    resp = client.post("/api/batch/transcribe",
                      files={"file": ("test.txt", b"not audio", "text/plain")},
                      data={"model_size": "base.en"})
    assert resp.status_code == 400

def test_get_job_status(sample_audio):
    with open(sample_audio, "rb") as f:
        upload = client.post("/api/batch/transcribe",
                            files={"file": ("sample.wav", f, "audio/wav")},
                            data={"model_size": "base.en"})
    job_id = upload.json()["job_id"]

    status = client.get(f"/api/batch/jobs/{job_id}")
    assert status.status_code == 200
    assert status.json()["status"] in ["queued", "processing", "completed"]

def test_delete_job(sample_audio):
    with open(sample_audio, "rb") as f:
        upload = client.post("/api/batch/transcribe",
                            files={"file": ("sample.wav", f, "audio/wav")},
                            data={"model_size": "base.en"})
    job_id = upload.json()["job_id"]

    delete = client.delete(f"/api/batch/jobs/{job_id}")
    assert delete.status_code == 200

    status = client.get(f"/api/batch/jobs/{job_id}")
    assert status.status_code == 404
```

**Pattern**: Follow `test_pipeline.py` patterns

---

### Step 9: Frontend Tests

**File**: `frontend/src/components/BatchUpload.test.tsx`

Create component tests (see full tests in architectural plan above)

Key tests:
- Renders upload zone
- Shows file info on selection
- Shows config options
- Shows upload button
- Handles errors

**Pattern**: Follow existing component test patterns

---

### Step 10: Verify Dependencies

Check `backend/requirements.txt` for `python-multipart`. Add if missing:

```bash
python-multipart>=0.0.6
```

---

## Patterns to Follow

### Backend

| Pattern | Reference | Usage |
|---------|-----------|-------|
| Frozen dataclasses | `src/types.py` | All types (BatchJob, BatchConfig) |
| FastAPI routers | `src/websocket_server.py` | Router creation |
| Error handling | `src/pipeline.py` | Try-except with logging |
| Temp file cleanup | `src/pipeline.py:286-312` | Always cleanup in finally |

### Frontend

| Pattern | Reference | Usage |
|---------|-----------|-------|
| Component structure | `AudioCapture.tsx` | State + handlers |
| Custom hooks | `useWebSocket.ts` | Async + errors |
| CSS variables | `App.css` | Color scheme |
| Store integration | `transcriptStore.ts` | Zustand updates |

---

## Dependencies

### Backend
- `python-multipart` - FastAPI file uploads (check if present, add to requirements.txt if needed)

### Frontend
- No new dependencies (using React 19, TypeScript, browser APIs)

---

## Test Plan

### Unit Tests (Priority: High)
- BatchConfig validation
- BatchJob serialization
- File upload endpoint
- Status retrieval
- Job deletion

### Integration Tests (Priority: High)
- End-to-end: Upload → Process → Display
- Error handling: Invalid files, network errors
- Model selection: Verify quality differences

### Quality Benchmarks (Priority: Medium)
- WER (Word Error Rate) < 15%
- RTF (Real-Time Factor) < 0.5 on GPU
- DER (Diarization Error Rate) < 20%

---

## Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Large file timeout | Medium | High | Add progress, recommend < 500MB |
| Memory exhaustion | Low | High | Future: streaming file processing |
| First model download delay | High | Medium | Document delay, add loading indicator |
| Concurrent uploads | Low | Medium | Add queue limit (max 5 jobs) |
| Missing python-multipart | Low | Low | Check + add to requirements.txt |

---

## Execution Instructions for /implement

This plan is ready for Sonnet execution:

1. **Stage 1 (Discover)**: Verify files with Haiku
2. **Stage 2 (Plan)**: SKIP - use this plan
3. **Stage 3 (Write)**: Sonnet executes steps 1-10
4. **Stage 4 (Verify)**: Sonnet runs tests
5. **Stage 5 (Fix)**: Opus fixes issues if found

**Critical**: Follow steps exactly, use specified file paths, implement referenced patterns.

---

## Validation Checklist

- ✅ All file paths specified
- ✅ All patterns have references
- ✅ Steps have explicit code
- ✅ Types fully defined
- ✅ Tests specified
- ✅ Risks identified
- ✅ Quality settings documented

**Sonnet Executability**: READY
