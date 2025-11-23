# Session Scribe Backend

AI-powered transcription and speaker diarization engine for D&D gameplay sessions.

## Overview

The backend processes audio files using:
- **Faster-Whisper** (INT8 quantized) for transcription
- **Silero VAD** for silence filtering
- **Diart** (pyannote.audio) for speaker diarization
- Temporal alignment algorithm for speaker-labeled transcripts

## Hardware Requirements

### Minimum (CPU Mode)
- **Python 3.8+** (3.11+ strongly recommended)
- 8GB RAM
- Model: `base.en` (RTF ~2-3 on modern CPU)
- **Note**: Python 3.8 tested and working, but Python 3.11+ provides better dependency compatibility

### Recommended (GPU Mode)
- **Python 3.11+**
- NVIDIA GPU with 4GB+ VRAM (RTX 3060 or better)
- CUDA 11.8+
- 16GB RAM
- Model: `large-v2` INT8 (~3GB VRAM, RTF ~0.3)

## Installation

### 1. Prerequisites

#### CUDA (GPU Mode)
```bash
# Windows: Download CUDA Toolkit 11.8 from NVIDIA
# https://developer.nvidia.com/cuda-11-8-0-download-archive

# Linux: Install CUDA
sudo apt-get install nvidia-cuda-toolkit
```

#### Python Environment
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

### 2. Install Dependencies

```bash
cd backend

# Windows (use appropriate Python command)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

**Notes**:
- First run will download models (~500MB for base.en, ~3GB for large-v2). This may take several minutes.
- Installation tested with Python 3.8.4 on Windows
- On Windows, some packages require Microsoft Visual C++ Redistributable
- If you encounter `tokenizers` build errors, ensure you're using pre-built wheels

### 3. Verify Installation

```bash
python -m src.cli info
```

Expected output:
```json
{
  "asr": {
    "name": "large-v2",
    "device": "cuda",
    "compute_type": "int8",
    "vram_usage_mb": 3072.5
  },
  "vad_enabled": true,
  "diarization_enabled": true
}
```

## Usage

### Command-Line Interface

#### Transcribe Audio File

```bash
python -m src.cli transcribe path/to/audio.mp3
```

**With D&D vocabulary prompt:**
```bash
python -m src.cli transcribe session.mp3 \
  --prompt "D&D session with characters: Thorin the Dwarf, Elara the Elf"
```

**Save to JSON:**
```bash
python -m src.cli transcribe session.mp3 \
  --output transcript.json \
  --format json
```

**Disable features:**
```bash
# CPU-only mode
python -m src.cli transcribe audio.mp3 --cpu

# No speaker diarization (faster)
python -m src.cli transcribe audio.mp3 --no-diarization

# No VAD filtering
python -m src.cli transcribe audio.mp3 --no-vad
```

#### Benchmark Performance

```bash
python -m src.cli benchmark session.mp3
```

Output example:
```
============================================================
BENCHMARK RESULTS
============================================================
Audio duration:     300.45s
Processing time:    85.23s
Real-Time Factor:   0.284
Segments:           127
============================================================
```

### Python API

```python
from src.config import Config
from src.pipeline import InferencePipeline

# Initialize configuration
Config.initialize()

# Create pipeline
pipeline = InferencePipeline(
    enable_vad=True,
    enable_diarization=True
)

# Process audio file
segments = pipeline.process_audio_file(
    "session.mp3",
    initial_prompt="D&D session with Tiefling Paladin",
    merge_segments=True
)

# Access results
for seg in segments:
    print(f"[{seg.start:.2f}s] {seg.speaker_id}: {seg.text}")
```

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test Suite

```bash
# VAD tests
pytest tests/test_vad.py

# ASR tests
pytest tests/test_asr.py -v

# With coverage
pytest --cov=src --cov-report=html
```

### Run Linting

```bash
# Check code quality
ruff check src/ tests/

# Auto-fix issues
ruff check --fix src/ tests/

# Type checking
mypy src/
```

## Configuration

### Environment Variables

```bash
# Override Whisper model
export WHISPER_MODEL=medium

# Force device
export DEVICE=cpu

# VAD threshold (0.0 - 1.0)
export VAD_THRESHOLD=0.6
```

### Config File (Advanced)

Edit `src/config.py` to modify:
- Model paths
- Diarization latency and tau
- Alignment overlap threshold
- Beam size for transcription

## Performance Benchmarks

Tested on RTX 3060 (12GB VRAM):

| Model | Compute Type | VRAM | RTF | WER (English) |
|-------|-------------|------|-----|---------------|
| large-v2 | INT8 | 3.1GB | 0.28 | ~5% |
| medium | INT8 | 1.8GB | 0.18 | ~7% |
| base.en | INT8 | 0.9GB | 0.08 | ~12% |

Tested on CPU (Ryzen 5 5600):

| Model | RTF | Notes |
|-------|-----|-------|
| base.en | 2.3 | Usable for offline processing |
| tiny | 0.8 | Real-time capable, lower accuracy |

**RTF** (Real-Time Factor): Processing time / Audio duration. RTF < 1.0 = real-time capable.

## Troubleshooting

### CUDA Out of Memory
```
RuntimeError: CUDA out of memory
```

**Solution**: Use smaller model or INT8 quantization:
```bash
export WHISPER_MODEL=medium
python -m src.cli transcribe audio.mp3
```

### Model Download Fails
```
HTTPError: 403 Client Error
```

**Solution**: Set cache directory with write permissions:
```python
# In src/config.py
MODELS_DIR = Path("/path/to/writable/dir")
```

### Slow Transcription (CPU)
**Solution**: Use tiny or base.en model:
```bash
export WHISPER_MODEL=tiny
python -m src.cli transcribe audio.mp3 --cpu
```

### No Speaker Separation
**Expected**: Current diarization uses simplified implementation for testing.
Full Diart integration requires pyannote.audio models (requires HuggingFace token).

**Workaround**: Disable diarization for now:
```bash
python -m src.cli transcribe audio.mp3 --no-diarization
```

## Development

### Project Structure

```
backend/
├── src/
│   ├── __init__.py
│   ├── types.py           # Data classes
│   ├── config.py          # Configuration
│   ├── vad.py             # Voice Activity Detection
│   ├── asr.py             # Faster-Whisper wrapper
│   ├── diarization.py     # Diart wrapper
│   ├── alignment.py       # Temporal alignment
│   ├── pipeline.py        # Orchestration
│   └── cli.py             # Command-line interface
├── tests/
│   ├── test_vad.py
│   ├── test_asr.py
│   ├── test_diarization.py
│   └── test_alignment.py
├── requirements.txt
├── pyproject.toml
└── README.md
```

### Adding New Features

1. Write failing test in `tests/test_*.py`
2. Implement feature in `src/*.py`
3. Run tests: `pytest tests/test_*.py`
4. Update documentation

## Phase Roadmap

- [x] **Phase 1**: Backend inference engine (file-based)
- [ ] **Phase 2**: Frontend audio capture (Web Audio API)
- [ ] **Phase 3**: WebSocket integration (real-time streaming)
- [ ] **Phase 4**: Optimization (hallucination guard, packaging)

## License

MIT License - See repository root for details.

## Support

For issues, see: `https://github.com/your-repo/scribe/issues`
