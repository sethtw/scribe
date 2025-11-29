# Project Progress

## High-Level Status

**Current Phase**: Phase 4 - Optimization & Polish (In Progress)

**Blocking Issues**: None

## Roadmap

- [x] Project Initialization (Repo setup, Claude config)
- [x] **Phase 1: Backend Inference Engine** ✅
- [x] **Phase 2: Frontend Audio Capture** ✅
- [x] **Phase 3: WebSocket Integration** ✅
- [ ] **Phase 4: Optimization & Polish** (In Progress)
  - [ ] Prompt engineering for D&D vocabulary
  - [x] Hallucination guard ✅
  - [x] Text deduplication pipeline ✅
  - [x] UI redesign (Story Stream with Speaker Rail) ✅
  - [x] Docker packaging ✅
  - [x] Pipeline Settings UI ✅
  - [x] Threshold Analysis Tool ✅
  - [x] Performance Telemetry ✅
  - [x] Sliding Window Mode ✅
  - [x] Prompt Carryover (VAD-gated) ✅
  - [x] Performance tuning ✅
  - [x] Batch 30s Mode (Quality Baseline) ✅

---

## Completed Tasks Log

### [2025-11-27] Batch 30s Mode - Whisper Quality Baseline ✅

**Summary**: Implemented batch_30s inference mode to provide optimal Whisper transcription quality and diagnostic capability.

**Purpose**:
1. **Quality Baseline**: Establish what Whisper can achieve under ideal conditions (30s input)
2. **Diagnostic Tool**: If batch mode is accurate but streaming isn't, the problem is in streaming logic

**Implementation**:

1. **New Inference Mode** (`types.py`, `pipelineConfig.ts`):
   - Added `batch_30s` to `VALID_INFERENCE_MODES`
   - Accumulates 30 seconds of audio before transcription
   - Uses Whisper's designed 30-second input window

2. **Backend Processing** (`pipeline.py`):
   - Added `_process_batch_30s()` method
   - Waits for 30s batch OR timeout (35s) to flush partial
   - Single-pass transcription (no interim updates, no stability tracking)
   - All segments marked `is_final=True`, `stability="stable"`
   - Integrated into `process_audio_stream()` branching logic

3. **Frontend Preset** (`pipelinePresets.ts`):
   - Added "Batch 30s (Quality Baseline)" preset
   - `max_buffer_seconds: 35` to accommodate 30s + 5s buffer
   - Clear description: "Optimal Whisper accuracy. High latency but best quality."

4. **Unit Tests** (`test_pipeline_batch.py`):
   - 9 comprehensive tests covering:
     - 30s accumulation before transcription
     - Timeout flush for partial batches
     - All segments marked stable/final
     - No interim updates
     - Buffer clearing after transcription
     - Continuous batch processing
     - Configuration switching

**Key Features**:
- **Latency**: 30 seconds (by design)
- **Quality**: Optimal Whisper accuracy (designed input window)
- **Simplicity**: No VAD segmentation, no interim updates, no deduplication
- **Diagnostic**: Isolates Whisper performance from streaming complexity

**Tests**: 410 tests passing (369 frontend + 41 backend including 9 new batch mode tests)

---

### [2025-11-27] Performance Tuning - Segment Stability & Hallucination Reduction ✅

**Summary**: Fixed segment overwrite issues in sliding window mode and hardened hallucination filtering.

**Root Cause Identified**: Sliding window returned ALL segments each time, causing frontend to replace existing stable text.

**Changes Made**:

1. **Backend Segment Deduplication** (`pipeline.py`):
   - Added `last_emitted_stable_word_count` tracking
   - Only emit NEW stable segments (skip already-emitted text)
   - Tentative segments always emitted (expected to update)

2. **Frontend Stability-Aware Logic** (`transcriptStore.ts`):
   - Stable segments NEVER replaced once added
   - Tentative segments can be replaced
   - Added stability-based logging

3. **ASR Anti-Hallucination Hardening** (`asr.py`):
   - `compression_ratio_threshold`: 2.4 → 1.8 (stricter)
   - `log_prob_threshold`: -1.0 → -0.7 (stricter)
   - `no_speech_threshold`: 0.6 → 0.65 (stricter)

4. **Post-ASR Hallucination Filter** (`pipeline.py`):
   - Applied `_detect_repetition()` to ALL segments (not just interim)
   - Added common Whisper hallucination patterns:
     - "thank you for watching", "subscribe to my channel", "see you next time", etc.

5. **Pre-ASR VAD Check for Interim Updates** (`pipeline.py`):
   - Added VAD verification in `_transcribe_interim()` before calling ASR
   - Prevents Whisper from hallucinating on silent audio during interim updates
   - Inactivity timeout already has its own speech verification

**Tests**: 424 tests passing (369 frontend + 55 targeted backend)

---

### [2025-11-27] Prompt Carryover for VAD-Gated Mode ✅

**Summary**: Applied prompt carryover from sliding window mode to VAD-gated mode, giving VAD-gated transcription semantic memory across segments.

#### Solution

Reused `PromptManager` class for context carryover in VAD-gated transcription:

```python
# _transcribe_speech_segment() - Final transcription path
dynamic_prompt = self.prompt_manager.get_prompt(base_prompt=initial_prompt)
# After transcription:
if is_final and aligned:
    committed_text = " ".join(seg.text for seg in aligned)
    self.prompt_manager.update_context(committed_text)

# _transcribe_interim() - Interim updates (read-only)
dynamic_prompt = self.prompt_manager.get_prompt(base_prompt=initial_prompt)
```

**How It Works**:
```
Segment 1: "The paladin attacks the dragon" → PromptManager stores text
Segment 2: "...and deals massive damage" → Prompt includes previous context
```

**Benefits**: No audio overhead, ~20 lines of code, backward compatible

**File Modified**: `backend/src/pipeline.py`

---

### [2025-11-27] Progressive Window for Faster Initial Output ✅

**Summary**: Reduced sliding window initial latency from 8s to 3s with `min_window_seconds` parameter.

```python
# Before: Required full 8s window
# After: Start at 3s, grow to 8s
min_samples = int(self.min_window_seconds * 16000)  # 3s
max_samples = int(self.transcription_window_seconds * 16000)  # 8s
window_samples = min(len(self.audio_buffer), max_samples)
```

**Files**: `backend/src/types.py`, `backend/src/pipeline.py`, `frontend/src/types/pipelineConfig.ts`, `frontend/src/config/pipelinePresets.ts`

---

### [2025-11-27] Sliding Window Mode Integration ✅

**Summary**: Integrated sliding window mode with Local Agreement (LCP algorithm) and PromptManager for improved transcription stability.

**Key Features**:
- `inference_mode: "vad_gated" | "sliding_window"` config option
- `_process_sliding_window()` method: 2s inference step, 8s window
- Stability tracking: segments marked "stable" or "tentative"
- Prompt carryover via PromptManager

**Architecture**:
```
Audio → Buffer → Every 2s: Extract 8s window → Transcribe with word timestamps
→ Local Agreement (LCP) → Stable/Tentative → Update PromptManager → Return segments
```

**Files**: `backend/src/pipeline.py` (+200 lines), `backend/src/local_agreement.py`, `backend/src/prompt_manager.py`

---

### [2025-11-27] RTF Benchmark Comparison ✅

| Mode | RTF | Words | Notes |
|------|-----|-------|-------|
| VAD-Gated | 0.995 | 182 | More words, higher RTF |
| Sliding Window | 0.370 | 158 | 62.8% faster, stability tracking |

Both modes achieve real-time (RTF < 1.0). Results in `tests/analysis_results/rtf_comparison_*.json`

---

### [2025-11-27] Frontend Stability Styling ✅

**Visual Design**:
- Stable: Solid black (#1A1A1A)
- Tentative: Dark gray (#555555) with dotted underline
- Interim: Light gray (#999999)

**Files**: `frontend/src/types/transcript.ts`, `frontend/src/components/TranscriptViewer.tsx/.css`

---

### [2025-11-27] Local Agreement & Prompt Carryover Foundation ✅

**Components Created**:
1. **LocalAgreementTracker** (`local_agreement.py`) - LCP algorithm for stability detection (17 tests)
2. **PromptManager** (`prompt_manager.py`) - Recursive prompt engineering with sanitization (23 tests)
3. **Type Extensions** - `StabilityState`, sliding window config params

---

### [2025-11-27] Pipeline Profile Options & Model Selection ✅

**Presets** (based on telemetry):
- GPU Quality (Recommended): RTF 0.42, 11% more words
- Maximum Performance: RTF 0.36
- CPU Optimized: RTF 0.37
- CPU Quality, Lightweight

**Key Finding**: CPU viable for real-time with base model. ASR is 98.5% of processing time.

---

### [2025-11-27] Performance Telemetry System ✅

**Backend**: `TelemetryCollector`, `StageMetrics`, `PipelineMetrics`, `TelemetrySummary`
**Frontend**: `TelemetryPanel` component, Zustand store, WebSocket integration

**Metrics**: RTF, Queue Wait, End-to-End Latency, Stage breakdown (VAD/ASR/Diarization/Alignment)

---

### [2025-11-27] Threshold Analysis Tool ✅

Self-contained test script (`test_threshold_analysis.py`) with 7 configuration presets. Key insight: `max_segment_duration=8.0` is critical - higher values lose words despite better confidence.

---

### [2025-11-26] Pipeline Settings UI ✅

Runtime pipeline configuration via WebSocket. 11 configurable parameters with validation. 7 presets (Balanced, Responsive, Stable, Multi-Speaker, Quiet Room, Noisy Room, Low Latency).

---

### [2025-11-26] Docker Containerization ✅

- **Backend**: CUDA + Python 3.11, multi-stage Dockerfile, hot reload
- **Frontend**: Node 20 Alpine, Vite HMR, nginx production
- **Orchestration**: docker-compose.yml (dev), docker-compose.prod.yml
- **Makefile**: 25+ commands

```bash
make up        # Start dev environment
make test      # Run all tests
make prod-up   # Start production
```

---

### [2025-11-26] UI Redesign & Text Deduplication ✅

**UI**: Story Stream design with Speaker Rail, paper-like aesthetic (#FAFAFA), monologue grouping
**Deduplication**: Backend `_deduplicate_segments()`, frontend word-level overlap detection, hallucination filter

---

### [2025-11-24] Phase 3 Complete - WebSocket Integration ✅

Full audio streaming: Frontend → WebSocket → Backend Pipeline → Transcript Display
- Audio routing: DualSourceAudioCapture → ScriptProcessorNode → PCM → base64 → WebSocket
- Backend: FastAPI WebSocket server, audio queue, broadcast to clients
- Frontend: useWebSocket hook, transcriptStore integration
- **209 tests** passing

---

### [2025-11-23] Phase 2 Complete - Frontend Audio Capture ✅

5 components, 2 core libraries, 2 hooks, 2 Zustand stores. 125 tests.
- Dual-source capture (mic + system audio via Web Audio API)
- VU meters, gain controls, browser compatibility detection
- D&D-themed dark mode

---

### [2025-11-23] Phase 1 Complete - Backend Inference Engine ✅

9 core modules (~2,000 LOC), 54 unit tests with TDD.
- Pipeline: VAD (Silero) → ASR (Faster-Whisper) → Diarization (Diart) → Alignment
- Automatic device detection, VRAM-based model selection, INT8 quantization
- CLI: `transcribe`, `benchmark`, `info`

---

### [2025-11-23] Python 3.11 Upgrade ✅

Upgraded from 3.8.4 → 3.11.9. NumPy 1.x → 2.x, PyTorch 2.1 → 2.9. 60+ packages updated.

---

### [2023-10-27] Project Initialized

Repository setup, Claude configuration, memory bank structure.
