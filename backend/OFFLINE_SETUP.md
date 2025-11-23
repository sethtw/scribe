# Offline Setup Guide

## Fully Offline Operation

Session Scribe is designed to run **completely offline** after initial setup. No cloud APIs, no authentication tokens required.

## Initial Setup (Requires Internet)

### 1. Download Models (One-Time)

```bash
cd backend
source venv/Scripts/activate
python -m src.cli info
```

This downloads (~150MB total):
- **Faster-Whisper base.en**: ~142MB (from HuggingFace, no auth needed)
- **Silero VAD**: ~2MB (from GitHub/torch.hub, no auth needed)

Models are cached locally:
- Whisper: `~/.cache/huggingface/hub/models--Systran--faster-whisper-base.en/`
- Silero VAD: `~/.cache/torch/hub/snakers4_silero-vad_master/`

### 2. After Initial Download

**You can now disconnect from the internet completely.**

All processing happens locally:
- ✅ Audio transcription (Faster-Whisper)
- ✅ Voice activity detection (Silero VAD)
- ✅ Speaker diarization (simplified version)
- ✅ Alignment logic
- ✅ WebSocket server (Phase 3)

## No External Services

Session Scribe does NOT:
- ❌ Call cloud APIs (Google, OpenAI, AWS, etc.)
- ❌ Send telemetry data
- ❌ Require authentication tokens
- ❌ Phone home to any servers
- ❌ Use proprietary software

## Open Source Stack

Every component is open-source:
- **Faster-Whisper**: Apache 2.0 License
- **CTranslate2**: MIT License
- **Silero VAD**: MIT License
- **PyTorch**: BSD License
- **FastAPI**: MIT License
- **Session Scribe**: MIT License

## Optional: Full Diarization (Requires HF Token)

If you want advanced speaker diarization later:

### Why pyannote.audio Needs a Token

pyannote.audio models require accepting license terms on HuggingFace:
1. Visit: https://huggingface.co/pyannote/speaker-diarization
2. Accept license agreement
3. Generate access token
4. Use token to download models

**This is optional.** The simplified diarization works offline without tokens.

### Enabling Advanced Diarization

```bash
# 1. Set HuggingFace token
export HF_TOKEN="hf_..."

# 2. Uncomment in requirements.txt
diart>=0.8.0
pyannote.audio>=3.1.0
pyannote.core>=5.0.0

# 3. Install
pip install diart pyannote.audio pyannote.core

# 4. Download models (one-time)
python -c "from pyannote.audio import Pipeline; Pipeline.from_pretrained('pyannote/speaker-diarization')"
```

After download, **remove the token and go offline**. Models are cached locally.

## Verifying Offline Operation

### Test 1: Disconnect Internet

```bash
# Disconnect WiFi, then run:
python -m src.cli info
```

Should work without errors.

### Test 2: Transcribe Audio Offline

```bash
# With internet disconnected:
python -m src.cli transcribe your_audio.mp3
```

Should transcribe successfully using cached models.

## Air-Gapped Deployment

For completely air-gapped systems:

### 1. Prepare on Online Machine

```bash
# Install and cache models
pip install -r requirements.txt
python -m src.cli info

# Locate cache directories
ls ~/.cache/huggingface/hub/
ls ~/.cache/torch/hub/
```

### 2. Transfer to Air-Gapped Machine

```bash
# Copy entire project + caches
rsync -av scribe/ airgap:/path/to/scribe/
rsync -av ~/.cache/huggingface/ airgap:~/.cache/huggingface/
rsync -av ~/.cache/torch/ airgap:~/.cache/torch/
```

### 3. Install Dependencies Offline

```bash
# Create wheel archive on online machine
pip wheel -r requirements.txt -w wheels/

# Transfer wheels/ directory to air-gapped machine
pip install --no-index --find-links=wheels/ -r requirements.txt
```

## Privacy Benefits

Running offline ensures:
- 🔒 **Audio never leaves your machine**
- 🔒 **No data sent to third parties**
- 🔒 **GDPR/HIPAA compliant** (no cloud processors)
- 🔒 **Works in secure environments** (classified networks, etc.)

## Performance

Offline operation has **no performance penalty**:
- Same RTF (Real-Time Factor) as online
- No network latency
- Faster startup (no version checks)

## Troubleshooting Offline Issues

### "Model not found"

Models weren't downloaded during online setup:
```bash
# Reconnect internet temporarily
python -m src.cli info  # Downloads models
# Disconnect internet again
```

### "Cannot connect to HuggingFace"

This warning is harmless if models are cached:
```bash
# Disable HuggingFace connectivity checks
export HF_HUB_OFFLINE=1
python -m src.cli transcribe audio.mp3
```

## Summary

✅ **Already configured for offline use**
✅ **No HuggingFace token required for core features**
✅ **No external API calls**
✅ **All open-source software**
✅ **Privacy-focused architecture**

Optional advanced diarization (pyannote) needs HF token for initial model download only.
After caching models locally, everything runs 100% offline.

---

**Session Scribe is designed for offline, privacy-conscious use from day one.**
