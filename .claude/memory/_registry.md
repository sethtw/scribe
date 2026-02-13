# Document Registry

> Central index of all documents with their extraction depth and metadata.

## Registry Stats

| Depth | Count | Percentage |
|-------|-------|------------|
| L0 (Discovery) | 39 | 66% |
| L1 (Triage) | 16 | 27% |
| L2 (Summary) | 3 | 5% |
| L3 (Deep) | 1 | 2% |
| **Total** | **59** | 100% |

Last scan: 2026-02-08
Last deep analysis: 2026-02-08 (pipeline.py promoted to L3)
Next available ID: DOC_160

---

## Quick Filters

### By Type
- [Source Code](#source-code)
- [Tests](#tests)
- [Configuration](#configuration)
- [Documentation](#documentation)

### By Depth
- [L2 (Summary)](#l2-entries)
- [L1 (Triage)](#l1-entries)
- [L0 (Discovery)](#l0-entries)

---

## L3 Entries
> Fully analyzed documents with deep understanding

| DOC_ID | Path | Lines | Complexity | Purpose |
|--------|------|-------|------------|---------|
| DOC_100 | backend/src/pipeline.py | 1566 | Very High | **Core orchestrator**: Coordinates VAD, ASR, diarization, alignment, LCP, prompt mgmt. 3 inference modes (vad_gated, sliding_window, batch_30s). 37 state variables. Frame tracking prevents re-transcription. Multi-layer hallucination detection.; Modified: 2026-02-12 13:21 |

---

## L2 Entries
> Summarized documents with key concepts extracted

| DOC_ID | Path | Lines | Purpose |
|--------|------|-------|---------|
| DOC_101 | backend/src/types.py | 509 | Frozen dataclasses: WordTimestamp, TranscriptSegment, AlignedSegment, PipelineConfig (26 params); Modified: 2026-02-12 12:32 |
| DOC_102 | backend/src/websocket_server.py | 665 | FastAPI WebSocket server, audio queue, telemetry broadcast, config hot-reload; Modified: 2026-02-12 13:11 |
| DOC_140 | frontend/src/lib/websocketClient.ts | 477 | TranscriptionWebSocket: bidirectional protocol, auto-reconnect, message routing; Modified: 2026-02-12 12:40 |

---

## L1 Entries
> Triaged documents with brief summaries

### Backend Source (L1)

| DOC_ID | Path | Lines | Purpose |
|--------|------|-------|---------|
| DOC_103 | backend/src/vad.py | 281 | SileroVAD: speech detection, probability traces, runtime threshold adjustment; Modified: 2026-02-12 13:11 |
| DOC_104 | backend/src/asr.py | 305 | WhisperASR: Faster-Whisper transcription, anti-hallucination params, confidence metadata; Modified: 2026-02-12 11:17 |
| DOC_105 | backend/src/diarization.py | 269 | StreamingDiarizer: Diart speaker ID with simple fallback; Modified: 2026-02-12 13:11 |
| DOC_106 | backend/src/alignment.py | 263 | Overlap voting alignment, segment merging, multi-speaker detection |
| DOC_107 | backend/src/local_agreement.py | 263 | LCP algorithm for streaming stability (stable vs tentative) |
| DOC_108 | backend/src/prompt_manager.py | 201 | Recursive Whisper prompting with 224-token limit; Modified: 2026-02-12 12:42 |
| DOC_109 | backend/src/telemetry.py | 279 | Thread-safe TelemetryCollector, rolling window, context manager timing |
| DOC_110 | backend/src/websocket_types.py | 540 | Bidirectional WebSocket protocol types (JSON serializable); Modified: 2026-02-12 12:39 |
| DOC_111 | backend/src/config.py | 174 | CUDA detection, model selection, env overrides; Modified: 2026-02-12 12:32 |
| DOC_112 | backend/src/cli.py | 300 | CLI: transcribe, benchmark, info commands |

### Frontend Source (L1)

| DOC_ID | Path | Lines | Purpose |
|--------|------|-------|---------|
| DOC_141 | frontend/src/hooks/useWebSocket.ts | 305 | WebSocket lifecycle, message routing, hallucination filtering; Modified: 2026-02-12 12:41 |
| DOC_142 | frontend/src/store/transcriptStore.ts | 174 | Transcript state with stability-aware segment replacement |
| DOC_143 | frontend/src/components/TranscriptViewer.tsx | 342 | "Story Stream" UI with speaker rail, typewriter effect; Modified: 2026-02-12 13:15 |
| DOC_144 | frontend/src/components/PipelineSettings.tsx | 444 | Pipeline config UI with presets and validation |
| DOC_145 | frontend/src/types/pipelineConfig.ts | 353 | Config schema, defaults, ranges, labels, validation; Modified: 2026-02-12 12:33 |
| DOC_146 | frontend/src/components/VADInspector.tsx | 296 | VAD probability + waveform visualization with wavesurfer.js |

---

## L0 Entries
> Discovered documents pending deeper analysis

### Backend Source (L0)

| DOC_ID | Path | Lines | Type |
|--------|------|-------|------|
| DOC_113 | backend/src/__init__.py | 4 | Package init |
| DOC_114 | backend/src/telemetry_types.py | 251 | Telemetry data structures |
| DOC_115 | backend/src/virtual_mic.py | 460 | Test audio injection client |

### Frontend Source (L0)

| DOC_ID | Path | Lines | Type |
|--------|------|-------|------|
| DOC_147 | frontend/src/main.tsx | 11 | React entry point |
| DOC_148 | frontend/src/App.tsx | 131 | Root component; Modified: 2026-02-12 12:45 |
| DOC_149 | frontend/src/types/audio.ts | 42 | Audio capture types |
| DOC_150 | frontend/src/types/transcript.ts | 46 | Transcript types |
| DOC_151 | frontend/src/types/telemetry.ts | 145 | Telemetry types + helpers |
| DOC_152 | frontend/src/types/debug.ts | 169 | Debug trace types |
| DOC_153 | frontend/src/config/audio.ts | 42 | Audio constants |
| DOC_154 | frontend/src/config/pipelinePresets.ts | 281 | Pipeline presets |
| DOC_155 | frontend/src/lib/audioCapture.ts | 285 | DualSourceAudioCapture class |
| DOC_156 | frontend/src/lib/audioEncoder.ts | 162 | OpusEncoder (MediaRecorder) |
| DOC_157 | frontend/src/hooks/useAudioContext.ts | 56 | Singleton AudioContext |
| DOC_158 | frontend/src/hooks/useAudioCapture.ts | 138 | Audio capture lifecycle |
| DOC_159 | frontend/src/hooks/useAudioStreaming.ts | 176 | Audio→WebSocket bridge |
| DOC_160 | frontend/src/hooks/useTypewriter.ts | 118 | Typewriter reveal effect |
| DOC_161 | frontend/src/store/audioStore.ts | 76 | Audio state |
| DOC_162 | frontend/src/store/telemetryStore.ts | 95 | Telemetry state |
| DOC_163 | frontend/src/store/pipelineConfigStore.ts | 150 | Pipeline config state (persisted) |
| DOC_164 | frontend/src/store/debugStore.ts | 180 | Debug traces state |
| DOC_165 | frontend/src/utils/audioValidation.ts | 123 | Browser compat checks |
| DOC_166 | frontend/src/utils/textDeduplication.ts | 143 | Anchor heuristic dedup |
| DOC_167 | frontend/src/utils/silenceGate.ts | 197 | Hallucination filter |
| DOC_168 | frontend/src/components/AudioCapture.tsx | 140 | Record controls |
| DOC_169 | frontend/src/components/AudioLevelMeter.tsx | 58 | VU meter |
| DOC_170 | frontend/src/components/GainControls.tsx | 100 | Gain sliders |
| DOC_171 | frontend/src/components/BrowserWarning.tsx | 58 | Browser compat warning |
| DOC_172 | frontend/src/components/TelemetryPanel.tsx | 189 | RTF metrics display |
| DOC_173 | frontend/src/components/ConfidenceChip.tsx | 166 | Confidence visualization |
| DOC_174 | frontend/src/components/DebugPanel.tsx | 216 | Debug controls |
| DOC_175 | frontend/src/components/LatencyWaterfall.tsx | 182 | Per-chunk timing chart |
| DOC_176 | frontend/src/components/StateLedger.tsx | 164 | State transition timeline |

---

## Configuration

| DOC_ID | Path | Type |
|--------|------|------|
| DOC_700 | backend/pyproject.toml | Ruff + MyPy + Pytest config |
| DOC_701 | backend/requirements.txt | Python dependencies; Modified: 2026-02-12 12:32 |
| DOC_702 | frontend/package.json | Node dependencies + scripts |
| DOC_703 | frontend/tsconfig.json | TypeScript config (references) |
| DOC_704 | frontend/vite.config.ts | Vite build config |
| DOC_705 | frontend/vitest.config.ts | Vitest test config |
| DOC_706 | docker-compose.yml | Dev environment; Modified: 2026-02-12 11:44 |
| DOC_707 | docker-compose.prod.yml | Production environment |
| DOC_708 | Makefile | Build automation |

---

## Documentation

| DOC_ID | Path | Type |
|--------|------|------|
| DOC_800 | README.md | Project documentation |
| DOC_801 | DOCKER.md | Docker setup guide |
| DOC_802 | CLAUDE.md | AI assistant instructions; Modified: 2026-02-08 12:12 |

---

## ID Allocation Status

| Range | Purpose | Used | Available |
|-------|---------|------|-----------|
| DOC_001-099 | Memory | 0 | 99 |
| DOC_100-199 | Backend Source | 16 | 84 |
| DOC_140-199 | Frontend Source | 37 | 23 |
| DOC_500-699 | Tests | 0 | 200 |
| DOC_700-799 | Config | 9 | 91 |
| DOC_800-899 | Docs | 3 | 97 |
