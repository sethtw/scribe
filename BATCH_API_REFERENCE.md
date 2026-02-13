# Batch Transcription API Reference

## Endpoints

### POST /api/batch/transcribe

Upload an audio file and start batch transcription.

**Request**: `multipart/form-data`

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| file | File | Yes | - | Audio file (WAV, MP3, FLAC, M4A, OGG, Opus) |
| model_size | string | No | large-v2 | Whisper model (tiny, base, small, medium, large-v2) |
| enable_vad | boolean | No | true | Enable voice activity detection |
| enable_diarization | boolean | No | true | Enable speaker diarization |
| initial_prompt | string | No | "" | Initial prompt for Whisper |
| language | string | No | en | Language code (en, es, fr, de, etc.) |

**Response**: `200 OK`

```json
{
  "job_id": "uuid",
  "filename": "sample.wav",
  "status": "completed",
  "config": {
    "model_size": "large-v2",
    "device": "auto",
    "compute_type": "int8",
    "enable_vad": true,
    "enable_diarization": true,
    "merge_segments": true,
    "initial_prompt": "",
    "language": "en"
  },
  "created_at": "2024-01-01T00:00:00Z",
  "started_at": "2024-01-01T00:00:01Z",
  "completed_at": "2024-01-01T00:00:10Z",
  "error_message": null,
  "result": [
    {
      "text": "Hello world",
      "speaker_id": "SPEAKER_00",
      "start": 0.0,
      "end": 1.5,
      "is_final": true,
      "confidence": 0.95,
      "stability": "stable"
    }
  ],
  "audio_duration_seconds": 10.0,
  "processing_time_seconds": 3.5,
  "rtf": 0.35
}
```

**Error Responses**:
- `400 Bad Request`: Invalid file format or configuration
- `500 Internal Server Error`: Processing failed

---

### GET /api/batch/jobs/{job_id}

Get status and results of a batch transcription job.

**Request**: None

**Response**: `200 OK`

Same format as POST /api/batch/transcribe response.

**Error Responses**:
- `404 Not Found`: Job not found

---

### DELETE /api/batch/jobs/{job_id}

Delete a batch transcription job.

**Request**: None

**Response**: `200 OK`

```json
{
  "message": "Job deleted successfully"
}
```

**Error Responses**:
- `404 Not Found`: Job not found

---

## Job Status Values

| Status | Description |
|--------|-------------|
| queued | Job created, waiting to process |
| processing | Currently transcribing audio |
| completed | Transcription finished successfully |
| failed | Transcription failed (see error_message) |

---

## Model Sizes

| Model | Speed | Accuracy | VRAM (GPU) | Recommended Use |
|-------|-------|----------|------------|-----------------|
| tiny | Fastest | Lowest | ~1GB | Quick tests, low-end hardware |
| base | Very Fast | Low | ~1GB | Fast previews |
| small | Fast | Good | ~2GB | Balanced speed/quality |
| medium | Moderate | Very Good | ~5GB | High quality |
| large-v2 | Slow | Best | ~10GB | Maximum quality |

---

## Example Usage

### cURL

```bash
# Upload and transcribe
curl -X POST http://localhost:8000/api/batch/transcribe \
  -F "file=@sample.wav" \
  -F "model_size=large-v2" \
  -F "enable_vad=true" \
  -F "enable_diarization=true" \
  -F "initial_prompt=" \
  -F "language=en"

# Get job status
curl http://localhost:8000/api/batch/jobs/{job_id}

# Delete job
curl -X DELETE http://localhost:8000/api/batch/jobs/{job_id}
```

### JavaScript (Fetch)

```javascript
// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('model_size', 'large-v2');
formData.append('enable_vad', 'true');
formData.append('enable_diarization', 'true');
formData.append('initial_prompt', '');
formData.append('language', 'en');

const response = await fetch('http://localhost:8000/api/batch/transcribe', {
  method: 'POST',
  body: formData,
});

const result = await response.json();
console.log(result);
```

### Python (requests)

```python
import requests

# Upload file
with open('sample.wav', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/batch/transcribe',
        files={'file': f},
        data={
            'model_size': 'large-v2',
            'enable_vad': 'true',
            'enable_diarization': 'true',
            'initial_prompt': '',
            'language': 'en',
        }
    )

result = response.json()
print(result)
```

---

## Performance Notes

- **RTF (Real-Time Factor)**: Processing time / audio duration
  - RTF < 1.0: Faster than real-time
  - RTF = 1.0: Real-time
  - RTF > 1.0: Slower than real-time

- **Typical RTF values** (NVIDIA RTX 3060):
  - tiny: 0.1-0.2 (10x faster than real-time)
  - base: 0.2-0.3
  - small: 0.3-0.4
  - medium: 0.5-0.7
  - large-v2: 0.8-1.2

- **CPU fallback**: 5-10x slower than GPU

---

## Supported Audio Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| WAV | .wav | Uncompressed, best compatibility |
| MP3 | .mp3 | Common compressed format |
| FLAC | .flac | Lossless compression |
| M4A | .m4a | Apple audio format |
| OGG | .ogg | Ogg Vorbis |
| Opus | .opus | Modern codec |

Files are automatically converted to 16kHz mono PCM for processing.
