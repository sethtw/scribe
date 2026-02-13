# Architecture Patterns

> Project structure, pipeline architecture, and key design decisions for Session Scribe.

## Project Structure

### Full Layout
```
backend/
├── src/
│   ├── __init__.py          # Package init, version
│   ├── config.py            # CUDA detection, model selection, env overrides
│   ├── types.py             # Core types (frozen dataclasses, PipelineConfig)
│   ├── vad.py               # SileroVAD - voice activity detection
│   ├── asr.py               # WhisperASR - speech recognition
│   ├── diarization.py       # StreamingDiarizer - speaker identification
│   ├── alignment.py         # Transcript-speaker temporal alignment
│   ├── local_agreement.py   # LCP algorithm for streaming stability
│   ├── prompt_manager.py    # Recursive Whisper prompt engineering
│   ├── pipeline.py          # InferencePipeline - core orchestrator
│   ├── telemetry.py         # TelemetryCollector - performance metrics
│   ├── telemetry_types.py   # Telemetry data structures
│   ├── websocket_server.py  # FastAPI WebSocket server
│   ├── websocket_types.py   # Protocol message types
│   ├── cli.py               # Command-line interface
│   └── virtual_mic.py       # Test audio injection client
├── tests/                    # 152 test files
├── test_audio/               # Audio fixtures
├── scripts/                  # Utility scripts
└── requirements.txt

frontend/
├── src/
│   ├── main.tsx              # React entry point
│   ├── App.tsx               # Root component - layout orchestrator
│   ├── components/
│   │   ├── AudioCapture.tsx      # Record controls, permissions
│   │   ├── AudioLevelMeter.tsx   # VU meter visualization
│   │   ├── GainControls.tsx      # Mic/system gain sliders
│   │   ├── BrowserWarning.tsx    # Compatibility checks
│   │   ├── PipelineSettings.tsx  # Pipeline config UI (444 lines)
│   │   ├── TelemetryPanel.tsx    # RTF and stage metrics
│   │   ├── TranscriptViewer.tsx  # "Story Stream" display (342 lines)
│   │   ├── ConfidenceChip.tsx    # Color-coded confidence display
│   │   ├── DebugPanel.tsx        # Debug mode controls
│   │   ├── LatencyWaterfall.tsx  # Per-chunk timing chart
│   │   ├── StateLedger.tsx       # State transition timeline
│   │   └── VADInspector.tsx      # VAD probability + waveform (296 lines)
│   ├── hooks/
│   │   ├── useAudioContext.ts    # Singleton AudioContext
│   │   ├── useAudioCapture.ts    # Capture lifecycle
│   │   ├── useAudioStreaming.ts  # Audio→WebSocket bridge
│   │   ├── useTypewriter.ts      # Character reveal effect
│   │   └── useWebSocket.ts       # WebSocket lifecycle + routing
│   ├── store/
│   │   ├── audioStore.ts         # Recording state, levels, gain
│   │   ├── transcriptStore.ts    # Segments, speakers, stability
│   │   ├── telemetryStore.ts     # Performance metrics
│   │   ├── pipelineConfigStore.ts# Pipeline config (persisted)
│   │   └── debugStore.ts         # Debug traces, mode
│   ├── types/
│   │   ├── audio.ts              # Audio capture types
│   │   ├── transcript.ts         # Transcript/speaker types
│   │   ├── telemetry.ts          # Telemetry types + helpers
│   │   ├── pipelineConfig.ts     # Config schema + validation
│   │   └── debug.ts              # Debug trace types
│   ├── lib/
│   │   ├── audioCapture.ts       # DualSourceAudioCapture class
│   │   ├── audioEncoder.ts       # OpusEncoder (MediaRecorder)
│   │   └── websocketClient.ts    # TranscriptionWebSocket class
│   ├── utils/
│   │   ├── audioValidation.ts    # Browser compat checks
│   │   ├── textDeduplication.ts  # Anchor heuristic dedup
│   │   └── silenceGate.ts        # Hallucination filter
│   └── config/
│       ├── audio.ts              # Audio constants (16kHz, mono)
│       └── pipelinePresets.ts    # Pre-built pipeline configs
├── package.json
├── vite.config.ts
└── vitest.config.ts
```

## Pipeline Architecture

### Core Data Flow
```
Audio Input (PCM 16kHz mono)
    ↓
┌─────────────────────────┐
│ SileroVAD               │  ← Extremely fast (RTF ~0.004)
│ Detect speech/silence   │
│ Return speech segments  │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ WhisperASR              │  ← Main bottleneck (RTF 0.3-0.5 GPU)
│ Transcribe speech       │
│ Word-level timestamps   │
│ Confidence metadata     │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ StreamingDiarizer       │  ← Optional (Diart/fallback)
│ Identify speakers       │
│ Speaker segments        │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Alignment               │  ← Overlap voting
│ Match transcript→speaker│
│ Merge adjacent segments │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Local Agreement (LCP)   │  ← Sliding window mode only
│ Determine stability     │
│ Stable vs tentative     │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Prompt Manager          │
│ Update Whisper context  │
│ Recursive prompting     │
└────────────┬────────────┘
             ↓
Output: AlignedSegment (text, speaker, timing, confidence, stability)
```

### Inference Modes

| Mode | Description | Best For |
|------|-------------|----------|
| `vad_gated` | VAD detects speech → transcribe complete segment | Default, low hallucination |
| `sliding_window` | Continuous window with LCP stability | Lowest latency, experimental |
| `batch_30s` | Fixed 30s chunks (optimal Whisper input) | Best quality baseline |

### WebSocket Protocol

**Client → Server:**
| Message | Purpose |
|---------|---------|
| `audio_chunk` | Base64 PCM audio data |
| `control` | start/stop/reset session |
| `configuration` | Pipeline parameter updates |
| `debug_mode` | Enable/disable debug traces |

**Server → Client:**
| Message | Purpose |
|---------|---------|
| `transcript_segment` | Final/interim transcription |
| `speaker_update` | Speaker label changes |
| `status_update` | Pipeline status changes |
| `configuration_ack` | Config update confirmation |
| `telemetry_update` | Performance metrics (5s interval) |
| `vad_debug_trace` | VAD probability + threshold |
| `asr_confidence_trace` | Per-word confidence data |

---

## Key Design Decisions

### Frozen Dataclasses (Backend)
All core types use `@dataclass(frozen=True)` for immutability. This prevents accidental mutation in the pipeline and makes debugging easier. PipelineConfig has 26 validated parameters with min/max ranges.

### Frame Tracking
The pipeline tracks `session_sample_count`, `last_transcribed_sample`, and `buffer_start_sample` to prevent re-transcription of already-processed audio. This is critical for the VAD-gated mode.

### Hallucination Prevention (Multi-Layer)
1. **ASR Parameters**: `compression_ratio_threshold=1.8`, `log_prob_threshold=-0.7`, `no_speech_threshold=0.65`
2. **Post-processing**: Pattern matching for YouTube-style filler, repetitive phrases, music markers
3. **Frontend filter**: `silenceGate.ts` for client-side filtering
4. **Confidence metadata**: avg_logprob, no_speech_prob, compression_ratio passed through for visualization

### Local Agreement (LCP)
Based on research paper "Turning Whisper into Real-Time Transcription System". Uses Longest Common Prefix algorithm to compare consecutive hypotheses. Text agreed upon by N hypotheses (default 2) is marked "stable"; the rest is "tentative".

### Zustand with Persistence
`transcriptStore` and `pipelineConfigStore` use localStorage persistence so config survives page reloads. Other stores (audio, telemetry, debug) are ephemeral.

### Telemetry Design
Thread-safe `TelemetryCollector` with context manager timing (`measure_stage()`). Rolling window (30s default) prevents unbounded memory. Broadcast to frontend every 5 seconds via WebSocket.

---

## Layer Dependencies

```
Frontend Components
    ↓
Frontend Hooks (useWebSocket, useAudioCapture, useAudioStreaming)
    ↓
Frontend Libs (TranscriptionWebSocket, DualSourceAudioCapture)
    ↓
WebSocket Protocol (websocket_types.py ↔ types/*.ts)
    ↓
WebSocket Server (websocket_server.py)
    ↓
InferencePipeline (pipeline.py)
    ↓
ML Components (VAD, ASR, Diarization, Alignment, LocalAgreement)
    ↓
Core Types (types.py) + Config (config.py)
```

**Rule**: Dependencies flow downward. ML components never import from server layer.

---

## Configuration Management

### Backend Config Chain
```
config.py (defaults + CUDA detection)
    ↓ overridden by
Environment variables (WHISPER_MODEL, etc.)
    ↓ overridden by
WebSocket configuration messages (runtime)
    ↓
Pipeline.configure() → hot-reload
```

### Frontend Config Chain
```
PIPELINE_CONFIG_DEFAULTS (types/pipelineConfig.ts)
    ↓ overridden by
Pipeline presets (config/pipelinePresets.ts)
    ↓ overridden by
User adjustments (PipelineSettings component)
    ↓ persisted to
localStorage (pipelineConfigStore)
    ↓ sent via
WebSocket configuration message → backend
```

---

## Error Handling

### Backend
- ML models have graceful fallbacks (GPU→CPU, Diart→simple diarization)
- Pipeline catches exceptions per-chunk, logs, and continues
- WebSocket server handles disconnect/reconnect

### Frontend
- Browser compatibility warnings (BrowserWarning component)
- WebSocket auto-reconnect with exponential backoff
- Audio permission error handling with user guidance

---

## Cross-References

- **Skills**: architecture patterns used by feature-integration
- **Rules**: security.md for auth patterns
- **Updated by**: /analyze, /initialize commands
