# Concepts Index

> Graph of key concepts discovered across the codebase with cross-references.

## Concept Stats

| Metric | Count |
|--------|-------|
| Total Concepts | 23 |
| With 3+ References | 8 |
| Orphaned (1 ref) | 8 |

---

## Concept Categories

### Architecture
> System design, patterns, structures

- [[InferencePipeline]] - Core orchestrator
- [[WebSocketProtocol]] - Real-time communication
- [[FrozenDataclasses]] - Immutable types
- [[PipelineConfig]] - 26-parameter configuration
- [[ThreeInferenceModes]] - vad_gated, sliding_window, batch_30s
- [[RuntimeReconfiguration]] - Hot-reload pipeline parameters
- [[BufferManagement]] - Circular buffer with overflow protection

### Domain
> Business logic, domain models

- [[VADGating]] - Voice activity detection filtering
- [[ASRTranscription]] - Speech-to-text with Whisper
- [[SpeakerDiarization]] - Who said what
- [[LocalAgreement]] - Streaming stability via LCP
- [[HallucinationPrevention]] - Multi-layer filtering
- [[RecursivePrompting]] - Whisper context management
- [[InterimUpdates]] - Responsive UI during long speech
- [[ProgressiveWindow]] - Start 3s, grow to 8s for stability

### Technical
> Implementation patterns, frameworks

- [[FrameTracking]] - Audio position tracking
- [[OverlapVoting]] - Transcript-speaker alignment
- [[TelemetryCollector]] - Performance monitoring
- [[RollingWindow]] - Bounded memory collections

### Infrastructure
> Build, deploy, operations

- [[DockerMultiStage]] - Dev + prod builds
- [[CUDAFallback]] - GPU→CPU graceful degradation
- [[ZustandPersistence]] - Frontend state persistence
- [[WebAudioAPI]] - Browser audio capture

---

## Concept Entries

## [[InferencePipeline]]

**Category**: Architecture
**Importance**: Core

### Definition
Central orchestrator in `pipeline.py` (1566 lines) that coordinates VAD, ASR, diarization, alignment, local agreement, and prompt management. Supports three inference modes: vad_gated, sliding_window, batch_30s.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | Primary implementation |
| DOC_102 | backend/src/websocket_server.py | Instantiated and driven by server |
| DOC_112 | backend/src/cli.py | Used for batch processing |
| DOC_141 | frontend/src/hooks/useWebSocket.ts | Receives pipeline output |

### Related Concepts
- [[VADGating]] - First pipeline stage
- [[ASRTranscription]] - Core processing stage
- [[LocalAgreement]] - Stability determination
- [[PipelineConfig]] - Runtime configuration

---

## [[WebSocketProtocol]]

**Category**: Architecture
**Importance**: Core

### Definition
Typed bidirectional JSON protocol between React frontend and FastAPI backend. Client sends audio chunks, control messages, configuration, and debug mode. Server sends transcript segments, speaker updates, status, telemetry, and debug traces.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_110 | backend/src/websocket_types.py | Protocol type definitions (540 lines) |
| DOC_102 | backend/src/websocket_server.py | Server-side implementation |
| DOC_140 | frontend/src/lib/websocketClient.ts | Client-side implementation |
| DOC_141 | frontend/src/hooks/useWebSocket.ts | React integration |

### Related Concepts
- [[InferencePipeline]] - Processes incoming audio
- [[TelemetryCollector]] - Broadcasts metrics via protocol

---

## [[VADGating]]

**Category**: Domain
**Importance**: Core

### Definition
Voice Activity Detection using Silero VAD model. Filters silence before ASR to prevent hallucination and reduce compute. Extremely fast (RTF ~0.004 on CPU). Provides probability traces for debug visualization.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_103 | backend/src/vad.py | SileroVAD class implementation |
| DOC_100 | backend/src/pipeline.py | First pipeline stage |
| DOC_146 | frontend/src/components/VADInspector.tsx | Debug visualization |
| DOC_164 | frontend/src/store/debugStore.ts | Trace storage |

### Related Concepts
- [[HallucinationPrevention]] - VAD is first defense
- [[InferencePipeline]] - Orchestrates VAD calls

---

## [[ASRTranscription]]

**Category**: Domain
**Importance**: Core

### Definition
Automatic Speech Recognition using Faster-Whisper (CTranslate2-optimized). Produces word-level timestamps and confidence metadata (avg_logprob, no_speech_prob, compression_ratio). Main performance bottleneck (RTF 0.3-0.5 GPU).

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_104 | backend/src/asr.py | WhisperASR class |
| DOC_100 | backend/src/pipeline.py | Transcription calls |
| DOC_173 | frontend/src/components/ConfidenceChip.tsx | Confidence display |

### Related Concepts
- [[RecursivePrompting]] - Provides context to Whisper
- [[HallucinationPrevention]] - ASR-level params

---

## [[LocalAgreement]]

**Category**: Domain
**Importance**: Core

### Definition
Implements Longest Common Prefix (LCP) algorithm from research paper "Turning Whisper into Real-Time Transcription System". Compares consecutive transcription hypotheses to determine which text is "stable" (agreed upon by N hypotheses) vs "tentative".

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_107 | backend/src/local_agreement.py | LCP algorithm implementation |
| DOC_100 | backend/src/pipeline.py | sliding_window mode |
| DOC_142 | frontend/src/store/transcriptStore.ts | Stability-aware segment replacement |
| DOC_143 | frontend/src/components/TranscriptViewer.tsx | Stable vs tentative display |

### Related Concepts
- [[InferencePipeline]] - Uses LCP in sliding_window mode
- [[FrameTracking]] - Tracks position for hypotheses

---

## [[HallucinationPrevention]]

**Category**: Domain
**Importance**: Core

### Definition
Multi-layer approach: (1) ASR parameters (compression_ratio, log_prob, no_speech thresholds), (2) Backend pattern matching (repetition, filler detection), (3) Frontend silenceGate filter (YouTube filler, music markers, low confidence).

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_104 | backend/src/asr.py | ASR-level thresholds |
| DOC_100 | backend/src/pipeline.py | Post-processing detection |
| DOC_167 | frontend/src/utils/silenceGate.ts | Client-side filtering |
| DOC_141 | frontend/src/hooks/useWebSocket.ts | Filter integration |

### Related Concepts
- [[VADGating]] - First defense (filter silence)
- [[ASRTranscription]] - Confidence metadata

---

## [[PipelineConfig]]

**Category**: Architecture
**Importance**: Core

### Definition
26-parameter configuration with validated min/max ranges. Covers model selection, VAD thresholds, timing, interim updates, and sliding window settings. Hot-reloadable at runtime via WebSocket.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_101 | backend/src/types.py | PipelineConfig dataclass |
| DOC_145 | frontend/src/types/pipelineConfig.ts | TypeScript mirror with validation |
| DOC_144 | frontend/src/components/PipelineSettings.tsx | Configuration UI |
| DOC_163 | frontend/src/store/pipelineConfigStore.ts | Persisted state |
| DOC_154 | frontend/src/config/pipelinePresets.ts | Pre-built configurations |

### Related Concepts
- [[InferencePipeline]] - Configured by PipelineConfig
- [[ZustandPersistence]] - Config persisted in localStorage

---

## [[TelemetryCollector]]

**Category**: Technical
**Importance**: Supporting

### Definition
Thread-safe performance monitoring with context manager timing (`measure_stage()`). Uses rolling deque window (30s default) for metrics aggregation. Designed for <1ms overhead per chunk.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_109 | backend/src/telemetry.py | TelemetryCollector class |
| DOC_114 | backend/src/telemetry_types.py | Data structures |
| DOC_102 | backend/src/websocket_server.py | 5s broadcast interval |
| DOC_162 | frontend/src/store/telemetryStore.ts | Frontend state |
| DOC_172 | frontend/src/components/TelemetryPanel.tsx | Metrics display |

### Related Concepts
- [[RollingWindow]] - Bounded memory for metrics
- [[WebSocketProtocol]] - Delivers telemetry to frontend

---

## [[SpeakerDiarization]]

**Category**: Domain
**Importance**: Supporting

### Definition
Speaker identification using Diart (pyannote.audio) with simple energy-based fallback when Diart unavailable. Produces speaker segments with timestamps that are aligned with transcript via overlap voting.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_105 | backend/src/diarization.py | StreamingDiarizer class |
| DOC_106 | backend/src/alignment.py | Speaker-transcript alignment |
| DOC_100 | backend/src/pipeline.py | Pipeline stage |

### Related Concepts
- [[OverlapVoting]] - Alignment mechanism
- [[InferencePipeline]] - Orchestrates diarization

---

## [[FrameTracking]]

**Category**: Technical
**Importance**: Core

### Definition
Tracks `session_sample_count`, `last_transcribed_sample`, and `buffer_start_sample` in pipeline to prevent re-transcription of already-processed audio. Critical for VAD-gated mode correctness. Uses absolute sample positions to maintain cursor across buffer overflow events.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | Frame counter management (Lines 113-116, 534-544) |

### Related Concepts
- [[InferencePipeline]] - Core implementation
- [[BufferManagement]] - Works with buffer overflow
- [[VADGating]] - Primary use case

### Notes
Frame tracking enables streaming without re-processing audio. When buffer overflows, only `buffer_start_sample` shifts; `last_transcribed_sample` remains absolute. This prevents transcription gaps.

---

## [[RecursivePrompting]]

**Category**: Domain
**Importance**: Supporting

### Definition
Accumulates committed transcription text and combines with base D&D prompt for Whisper context. Respects 224-token limit by keeping most recent tokens. Sanitizes brackets, dedupes words, normalizes whitespace.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_108 | backend/src/prompt_manager.py | PromptManager class |
| DOC_100 | backend/src/pipeline.py | Prompt updates after transcription |

### Related Concepts
- [[ASRTranscription]] - Consumes prompt context
- [[LocalAgreement]] - Committed text feeds prompts

---

## [[OverlapVoting]]

**Category**: Technical
**Importance**: Supporting

### Definition
Temporal alignment algorithm that assigns transcript segments to speakers by maximum overlap duration. Handles multi-speaker overlap detection and adjacent segment merging.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_106 | backend/src/alignment.py | Core algorithm |
| DOC_100 | backend/src/pipeline.py | Post-diarization alignment |

---

## [[ThreeInferenceModes]]

**Category**: Architecture
**Importance**: Core

### Definition
InferencePipeline supports 3 distinct inference modes: (1) **vad_gated** - default, uses VAD to segment speech then transcribes; (2) **sliding_window** - process every 2s with LCP stability tracking; (3) **batch_30s** - optimal 30s Whisper windows for quality baseline.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | Mode router (Line 390-401), implementations |
| DOC_145 | frontend/src/types/pipelineConfig.ts | InferenceMode type |
| DOC_144 | frontend/src/components/PipelineSettings.tsx | Mode selector UI |

### Related Concepts
- [[InferencePipeline]] - Contains mode implementations
- [[LocalAgreement]] - Used only in sliding_window mode
- [[VADGating]] - Core to vad_gated mode

### Notes
Each mode has different latency/quality tradeoffs. vad_gated=1-2s (best responsiveness), sliding_window=2s fixed (stability focus), batch_30s=30s (quality baseline).

---

## [[InterimUpdates]]

**Category**: Domain
**Importance**: Supporting

### Definition
During active speech in vad_gated mode, pipeline sends periodic interim transcriptions every 1.5s of the last 3s of audio. These are marked `is_final=False` and do NOT update frame tracking, allowing final transcription to correct errors.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | `_transcribe_interim()` method (Lines 957-1089) |

### Related Concepts
- [[VADGating]] - Enables responsive UI during long utterances
- [[FrameTracking]] - Interim does NOT advance cursor

### Notes
Interim updates double ASR inference during speech (interim + final), but provide responsive UX. Pre-ASR VAD check prevents hallucination on silence.

---

## [[ProgressiveWindow]]

**Category**: Domain
**Importance**: Supporting

### Definition
In sliding_window mode, transcription window grows from min_window_seconds (3s) to transcription_window_seconds (8s) as audio accumulates. Prevents unstable output at session start when insufficient context available.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | `_process_sliding_window()` (Lines 1205-1214) |

### Related Concepts
- [[LocalAgreement]] - Needs context to determine stability
- [[ThreeInferenceModes]] - Specific to sliding_window mode

---

## [[BufferManagement]]

**Category**: Technical
**Importance**: Core

### Definition
Circular buffer implementation with 30s max capacity. On overflow, drops oldest samples and updates `buffer_start_sample` tracking. Maintains 200ms context after transcription to prevent gaps.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | Buffer overflow logic (Lines 381-388), context retention (Lines 669-673) |

### Related Concepts
- [[FrameTracking]] - Updates tracking on overflow
- [[InferencePipeline]] - Core buffer management

### Notes
Buffer overflow is rare in normal operation due to max_segment_duration=5s forcing transcription. Overflow protection prevents OOM on extremely long silence.

---

## [[RuntimeReconfiguration]]

**Category**: Architecture
**Importance**: Core

### Definition
Pipeline supports hot-reload of configuration via `configure()` method. Changes take effect immediately without restart. Model/device changes trigger ASR reinitialization with graceful model swap.

### Appears In
| DOC_ID | File | Context |
|--------|------|---------|
| DOC_100 | backend/src/pipeline.py | `configure()` method (Lines 798-908), `_reinitialize_asr()` (Lines 910-955) |
| DOC_102 | backend/src/websocket_server.py | WebSocket configuration message handler |
| DOC_145 | frontend/src/types/pipelineConfig.ts | Config validation |

### Related Concepts
- [[PipelineConfig]] - Configuration schema
- [[InferencePipeline]] - Implements hot-reload
- [[WebSocketProtocol]] - Delivers config updates

### Notes
ASR reinitialization may take 1-2s during model swap. Old model is garbage collected after new model loads successfully.

---

## Alphabetical Index

| Concept | Category | References | Importance |
|---------|----------|------------|------------|
| [[ASRTranscription]] | Domain | 3 | Core |
| [[BufferManagement]] | Technical | 1 | Core |
| [[CUDAFallback]] | Infrastructure | 2 | Supporting |
| [[DockerMultiStage]] | Infrastructure | 2 | Supporting |
| [[FrameTracking]] | Technical | 1 | Core |
| [[FrozenDataclasses]] | Architecture | 2 | Supporting |
| [[HallucinationPrevention]] | Domain | 4 | Core |
| [[InferencePipeline]] | Architecture | 4 | Core |
| [[InterimUpdates]] | Domain | 1 | Supporting |
| [[LocalAgreement]] | Domain | 4 | Core |
| [[OverlapVoting]] | Technical | 2 | Supporting |
| [[PipelineConfig]] | Architecture | 5 | Core |
| [[ProgressiveWindow]] | Domain | 1 | Supporting |
| [[RecursivePrompting]] | Domain | 2 | Supporting |
| [[RuntimeReconfiguration]] | Architecture | 3 | Core |
| [[RollingWindow]] | Technical | 2 | Supporting |
| [[SpeakerDiarization]] | Domain | 3 | Supporting |
| [[TelemetryCollector]] | Technical | 5 | Supporting |
| [[ThreeInferenceModes]] | Architecture | 3 | Core |
| [[VADGating]] | Domain | 4 | Core |
| [[WebAudioAPI]] | Infrastructure | 2 | Supporting |
| [[WebSocketProtocol]] | Architecture | 4 | Core |
| [[ZustandPersistence]] | Infrastructure | 2 | Supporting |

---

## Concept Clusters

### Cluster: ML Pipeline
> Core audio processing pipeline components

- [[InferencePipeline]]
- [[VADGating]]
- [[ASRTranscription]]
- [[SpeakerDiarization]]
- [[OverlapVoting]]
- [[LocalAgreement]]
- [[RecursivePrompting]]
- [[FrameTracking]]

### Cluster: Quality & Reliability
> Ensuring transcription quality

- [[HallucinationPrevention]]
- [[LocalAgreement]]
- [[VADGating]]

### Cluster: Real-time Communication
> Frontend-backend data flow

- [[WebSocketProtocol]]
- [[TelemetryCollector]]
- [[PipelineConfig]]

### Cluster: Frontend State
> React state management

- [[ZustandPersistence]]
- [[WebAudioAPI]]
- [[PipelineConfig]]
