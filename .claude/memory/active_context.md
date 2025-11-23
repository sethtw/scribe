# Current Focus: Phase 2 - Frontend Audio Capture (CORE COMPLETE)

## Context

**Session Scribe** current state:
- ✅ **Phase 1 COMPLETE**: Backend inference engine fully implemented (54 tests)
- ✅ **Phase 2 - CORE IMPLEMENTATION COMPLETE**:
  - TypeScript types defined (audio.ts, transcript.ts, config/audio.ts)
  - `DualSourceAudioCapture` class implemented (15 tests passing - Web Audio API mixing)
  - `OpusEncoder` class implemented (19 tests passing - MediaRecorder wrapper)
  - Zustand stores created (audioStore, transcriptStore)
  - React hooks implemented (useAudioCapture, useAudioContext)
  - **Total: 34 frontend tests passing**
  - ✅ ESLint passing (zero errors)
  - ✅ Production build successful
- ⏸️ **Phase 2 - UI COMPONENTS PENDING**: AudioCapture, AudioLevelMeter, GainControls UI
- ❌ **Phase 3**: WebSocket integration pending

**Current Objective**: Core TDD implementation complete. UI components can be built next session.

**IMPORTANT LESSON LEARNED**:
- ✅ Tests MUST always run and pass (`npm test`)
- ✅ Tests excluded from production build (`tsconfig.app.json`) is CORRECT
- ✅ Tests still type-checked via Vitest with `tsconfig.test.json`
- ❌ NEVER disable tests to hide failures - fix the code or fix the tests

## Why This Sequence?

Per system_patterns.md Phase Boundaries:
1. Phase 1 ✅ Backend inference engine (file-based) - **COMPLETE**
2. **Phase 2 (NEXT)**: Frontend audio capture (no backend connection yet)
3. **Phase 3**: WebSocket integration + live UI
4. Phase 4: Optimization & packaging

This approach follows the principle: **Build and verify components independently before integration**

## Risk Assessment

### Phase 2 Risks (Frontend Audio Capture)
- **Browser Compatibility**: `getDisplayMedia` with system audio only works on Chrome/Edge/Opera (not Firefox on Windows)
- **Permissions UX**: Users must grant both microphone AND screen-share permissions
- **Gain Staging**: System audio (Discord, music) is typically 10-20dB louder than microphone; requires GainNode attenuation
- **Audio Context Lifecycle**: Must handle suspend/resume states (browser autoplay policies)
- **Chunk Size vs Latency**: MediaRecorder timeslice tradeoff (250ms = low latency but high overhead, 1000ms = opposite)

### Phase 3 Risks (WebSocket Integration)
- **Connection Resilience**: Must handle dropped connections during 4-hour sessions
- **Buffer Management**: Ring buffer required to queue audio during reconnection
- **Message Protocol**: Must define JSON schema for bidirectional communication
- **Backpressure Handling**: What happens if backend can't keep up with frontend audio rate?
- **State Synchronization**: Speaker mapping UI must stay in sync with backend diarization state

## External Dependencies

### Phase 2 (Frontend)
- Web Audio API (built into browsers)
- MediaStream Recording API (built into browsers)
- WebSocket client library (consider native WebSocket API vs library like Socket.io)
- React state management (consider Zustand or Jotai for transcript state)
- TypeScript type definitions for Web Audio API

### Phase 3 (Backend WebSocket Server)
- FastAPI with WebSocket support (already in requirements.txt)
- uvicorn ASGI server (already in requirements.txt)
- Async audio processing (refactor pipeline.py to use async/await)

## Plan: Phase 2 - Frontend Audio Capture

### File Creation Checklist

#### 1. Type Definitions (Type Safety Mandate)
- [ ] `frontend/src/types/audio.ts`
  - Type `AudioSourceType = 'microphone' | 'system'`
  - Interface `AudioStreamConfig { sampleRate: number, channels: number, ... }`
  - Interface `AudioChunk { data: Float32Array, timestamp: number, ... }`
  - Interface `RecordingState { isRecording: boolean, isPaused: boolean, ... }`

- [ ] `frontend/src/types/transcript.ts`
  - Interface `TranscriptSegment` (mirror backend types.py)
  - Interface `SpeakerSegment` (mirror backend types.py)
  - Interface `AlignedSegment` (mirror backend types.py)
  - Type `SpeakerMap = Record<string, string>` (speaker_id → custom name)

#### 2. Audio Capture Module (Core Feature)
- [ ] `frontend/src/lib/audioCapture.ts`
  - Class `DualSourceAudioCapture`
    - Method `async requestPermissions(): Promise<{mic: boolean, system: boolean}>`
    - Method `async startCapture(config: AudioStreamConfig): Promise<void>`
    - Method `stopCapture(): void`
    - Method `getAudioLevel(): { mic: number, system: number }` (for VU meter UI)
  - Uses AudioContext + GainNodes for mixing
  - Implements gain staging (system audio -15dB default)

- [ ] `frontend/src/lib/audioEncoder.ts`
  - Class `OpusEncoder` (wraps MediaRecorder with Opus codec)
    - Method `async start(stream: MediaStream, timeslice: number): Promise<void>`
    - Method `onDataAvailable(callback: (chunk: Blob) => void): void`
    - Method `stop(): void`
  - Validates Opus support (fallback to WebM if needed)

#### 3. State Management
- [ ] `frontend/src/store/audioStore.ts` (using Zustand or React Context)
  - State: `recordingState: RecordingState`
  - State: `audioLevels: { mic: number, system: number }`
  - State: `error: string | null`
  - Actions: `startRecording()`, `stopRecording()`, `setError()`

- [ ] `frontend/src/store/transcriptStore.ts`
  - State: `segments: AlignedSegment[]`
  - State: `speakerMap: SpeakerMap`
  - State: `isConnected: boolean`
  - Actions: `addSegment()`, `updateSpeakerName()`, `clearTranscript()`

#### 4. React Components
- [ ] `frontend/src/components/AudioCapture.tsx`
  - Button: "Start Recording" / "Stop Recording"
  - Permission status indicators
  - Error display
  - Integrates with audioStore

- [ ] `frontend/src/components/AudioLevelMeter.tsx`
  - VU meters for microphone and system audio
  - Visual feedback for gain staging
  - Red indicator if clipping detected

- [ ] `frontend/src/components/GainControls.tsx`
  - Sliders for microphone gain (0dB to +20dB)
  - Sliders for system audio gain (-30dB to 0dB)
  - Live preview of mixed audio level

- [ ] `frontend/src/components/TranscriptViewer.tsx` (stub for Phase 3)
  - Empty component with placeholder text
  - Will display live transcript in Phase 3

- [ ] `frontend/src/App.tsx` (refactor from boilerplate)
  - Replace Vite boilerplate with Session Scribe UI
  - Layout: Header + Audio Controls + Transcript Viewer
  - Apply dark theme (D&D aesthetic)

#### 5. Hooks (React Best Practices)
- [ ] `frontend/src/hooks/useAudioCapture.ts`
  - Wraps DualSourceAudioCapture class
  - Handles cleanup on unmount
  - Returns { startCapture, stopCapture, isRecording, error, audioLevels }

- [ ] `frontend/src/hooks/useAudioContext.ts`
  - Manages singleton AudioContext instance
  - Handles suspend/resume on page visibility change
  - Returns { audioContext, state }

#### 6. Utilities
- [ ] `frontend/src/utils/audioValidation.ts`
  - Function `validateBrowserSupport(): { supported: boolean, message: string }`
  - Function `checkAudioDevices(): Promise<{ hasMicrophone: boolean, hasAudioOutput: boolean }>`
  - Function `getRecommendedConfig(): AudioStreamConfig`

#### 7. Testing Setup
- [ ] `frontend/src/__tests__/audioCapture.test.ts`
  - Test case: `test_requestPermissions_success()`
  - Test case: `test_requestPermissions_denied()`
  - Test case: `test_gain_staging_attenuation()`
  - Uses vitest + @testing-library/react

- [ ] `frontend/src/__tests__/audioEncoder.test.ts`
  - Test case: `test_opus_encoding()`
  - Test case: `test_timeslice_chunks()`

#### 8. Configuration
- [ ] `frontend/src/config/audio.ts`
  - Export const `AUDIO_CONFIG = { sampleRate: 16000, channels: 1, ... }`
  - Export const `GAIN_DEFAULTS = { microphone: 0, system: -15 }`
  - Export const `CHUNK_SIZE_MS = 500` (balance latency/overhead)

#### 9. Documentation
- [ ] Update `frontend/README.md`
  - Browser compatibility table
  - Audio capture architecture diagram (ASCII art)
  - Troubleshooting: "System audio not capturing" → check Chrome/Edge

### Implementation Order (Atomic Steps - Phase 2)

**Step 1: Foundation & Types**
1. Create `types/audio.ts` with all audio-related TypeScript interfaces
2. Create `types/transcript.ts` mirroring backend types
3. Create `config/audio.ts` with constants
4. Install dependencies: `npm install zustand` (state management)

**Step 2: Audio Capture Core (TDD)**
5. Create `__tests__/audioCapture.test.ts` with failing tests
6. Implement `lib/audioCapture.ts` - DualSourceAudioCapture class
7. Test microphone-only capture first (simpler)
8. Test system audio capture (requires user interaction)
9. Test gain staging with GainNode manipulation
10. Verify tests pass

**Step 3: Audio Encoding**
11. Create `__tests__/audioEncoder.test.ts`
12. Implement `lib/audioEncoder.ts` - OpusEncoder wrapper
13. Verify Opus support detection works
14. Test chunk generation with different timeslices
15. Verify tests pass

**Step 4: State Management**
16. Create `store/audioStore.ts` (Zustand store)
17. Create `store/transcriptStore.ts` (stub for Phase 3)
18. Create `hooks/useAudioCapture.ts` integrating store + audioCapture
19. Create `hooks/useAudioContext.ts` for singleton management

**Step 5: UI Components (Bottom-Up)**
20. Create `components/AudioLevelMeter.tsx` (visual feedback)
21. Create `components/GainControls.tsx` (sliders)
22. Create `components/AudioCapture.tsx` (main control panel)
23. Create `components/TranscriptViewer.tsx` (placeholder for Phase 3)
24. Test each component in isolation with Storybook (optional)

**Step 6: Integration**
25. Refactor `App.tsx` - replace Vite boilerplate
26. Apply CSS styling (dark theme, D&D aesthetic)
27. Create `utils/audioValidation.ts` for browser checks
28. Add browser compatibility warning banner

**Step 7: Manual Testing**
29. Run `npm run dev` and test in Chrome
30. Grant microphone permission → verify VU meter shows levels
31. Grant screen-share permission → verify system audio capture
32. Test gain controls → verify attenuation works
33. Play Discord audio → verify mixed stream contains both sources
34. Test error states (deny permissions, no devices)

**Step 8: Documentation & Commit**
35. Update `frontend/README.md` with usage instructions
36. Screenshot of UI for documentation
37. Run `npm run lint` → fix any issues
38. Run `npm run build` → verify production build works
39. Commit: "feat(frontend): implement Phase 2 audio capture with Web Audio API"

### Verification Criteria (Phase 2 Complete)
- [ ] Browser compatibility check passes (warns if not Chrome/Edge/Opera)
- [ ] Microphone audio captured and displayed in VU meter
- [ ] System audio captured (tested with Discord/Spotify playback)
- [ ] Gain controls adjust audio levels correctly
- [ ] Mixed audio stream combines both sources
- [ ] MediaRecorder produces Opus-encoded WebM chunks
- [ ] UI displays error messages for permission denials
- [ ] Code passes linting (`npm run lint`)
- [ ] Production build succeeds (`npm run build`)
- [ ] No console errors during operation

---

## Plan: Phase 3 - WebSocket Integration

### File Modifications & Additions

#### Backend Changes (WebSocket Server)

- [ ] `backend/src/websocket_server.py` (NEW)
  - FastAPI app with WebSocket endpoint `/ws`
  - Handles binary audio chunks from frontend
  - Streams JSON responses (transcript segments)
  - Class `ConnectionManager` for multi-client support (future)

- [ ] `backend/src/streaming_pipeline.py` (NEW)
  - Refactor `pipeline.py` for streaming mode
  - Class `StreamingInferencePipeline`
  - Method `async process_audio_chunk(chunk: bytes) -> AsyncIterator[AlignedSegment]`
  - Maintains session state (speaker memory across chunks)

- [ ] `backend/src/protocol.py` (NEW)
  - Define Pydantic models for WebSocket messages
  - `ClientMessage` (audio chunk + metadata)
  - `ServerMessage` (transcript segment | error | status)
  - JSON schema versioning

- [ ] Modify `backend/src/pipeline.py`
  - Extract reusable logic from file-based pipeline
  - Shared logic between `InferencePipeline` and `StreamingInferencePipeline`

#### Frontend Changes (WebSocket Client)

- [ ] `frontend/src/lib/websocketClient.ts` (NEW)
  - Class `TranscriptionWebSocket`
  - Method `connect(url: string): Promise<void>`
  - Method `sendAudioChunk(chunk: Blob): void`
  - Method `onTranscript(callback: (segment: AlignedSegment) => void)`
  - Method `onError(callback: (error: Error) => void)`
  - Implements reconnection logic with exponential backoff
  - Ring buffer for queued chunks during disconnection

- [ ] `frontend/src/store/connectionStore.ts` (NEW)
  - State: `connectionState: 'disconnected' | 'connecting' | 'connected' | 'error'`
  - State: `serverUrl: string`
  - State: `latency: number` (ping-pong measurement)
  - Actions: `connect()`, `disconnect()`, `updateLatency()`

- [ ] Modify `frontend/src/store/transcriptStore.ts`
  - Add action: `addSegmentFromWebSocket(segment: AlignedSegment)`
  - Add action: `handleServerError(error: string)`

- [ ] Modify `frontend/src/components/AudioCapture.tsx`
  - Integrate WebSocket connection lifecycle
  - "Start Recording" → connect WebSocket → start audio capture
  - "Stop Recording" → stop capture → disconnect WebSocket

- [ ] `frontend/src/components/ConnectionStatus.tsx` (NEW)
  - Display connection state (connected, disconnected, reconnecting)
  - Display latency (ms)
  - Display server URL

- [ ] Modify `frontend/src/components/TranscriptViewer.tsx`
  - Replace placeholder with live transcript rendering
  - Auto-scroll to latest segment
  - Display speaker labels with color coding
  - Allow speaker renaming (edit speaker_0 → "Dungeon Master")

- [ ] `frontend/src/components/SpeakerManager.tsx` (NEW)
  - List all detected speakers
  - Input fields to rename speakers
  - Color picker for speaker color coding
  - Persist speaker mappings to localStorage

#### Integration Tests

- [ ] `backend/tests/test_websocket_server.py`
  - Test case: `test_websocket_connection_accepted()`
  - Test case: `test_audio_chunk_processing()`
  - Test case: `test_streaming_transcript_response()`
  - Test case: `test_disconnection_cleanup()`

- [ ] `frontend/src/__tests__/websocketClient.test.ts`
  - Test case: `test_connection_success()`
  - Test case: `test_reconnection_on_disconnect()`
  - Test case: `test_ring_buffer_during_outage()`

### Implementation Order (Atomic Steps - Phase 3)

**Step 1: Protocol Definition**
1. Create `backend/src/protocol.py` with Pydantic message schemas
2. Document JSON message format in protocol.py docstring
3. Create `frontend/src/types/protocol.ts` mirroring backend schemas

**Step 2: Backend WebSocket Server (TDD)**
4. Create `backend/tests/test_websocket_server.py` with failing tests
5. Implement `backend/src/websocket_server.py` - FastAPI WebSocket endpoint
6. Test connection handshake
7. Test audio chunk reception
8. Verify tests pass

**Step 3: Streaming Pipeline Refactor**
9. Create `backend/tests/test_streaming_pipeline.py`
10. Implement `backend/src/streaming_pipeline.py`
11. Refactor shared logic from `pipeline.py`
12. Test incremental audio processing (chunked input)
13. Test speaker memory persistence across chunks
14. Verify tests pass

**Step 4: Frontend WebSocket Client (TDD)**
15. Create `frontend/src/__tests__/websocketClient.test.ts`
16. Implement `frontend/src/lib/websocketClient.ts`
17. Test connection lifecycle
18. Test reconnection with exponential backoff
19. Test ring buffer for queued messages
20. Verify tests pass

**Step 5: State Management Integration**
21. Create `frontend/src/store/connectionStore.ts`
22. Modify `frontend/src/store/transcriptStore.ts` to handle WebSocket messages
23. Create `frontend/src/hooks/useWebSocket.ts` hook

**Step 6: UI Components**
24. Create `frontend/src/components/ConnectionStatus.tsx`
25. Create `frontend/src/components/SpeakerManager.tsx`
26. Modify `frontend/src/components/TranscriptViewer.tsx` for live updates
27. Modify `frontend/src/components/AudioCapture.tsx` to integrate WebSocket

**Step 7: End-to-End Testing**
28. Start backend WebSocket server: `uvicorn src.websocket_server:app`
29. Start frontend dev server: `npm run dev`
30. Test connection establishment
31. Test live transcription (speak into mic → see transcript appear)
32. Test speaker diarization (multiple speakers → different labels)
33. Test speaker renaming in UI
34. Test disconnection → reconnection (kill backend, restart)
35. Verify ring buffer prevents data loss during reconnection

**Step 8: Performance Tuning**
36. Measure end-to-end latency (audio capture → transcript display)
37. Tune chunk size if latency > 4 seconds
38. Optimize JSON serialization (consider msgpack if needed)
39. Add performance monitoring (RTF, latency metrics in UI)

**Step 9: Documentation & Commit**
40. Update `backend/README.md` with WebSocket server instructions
41. Update `frontend/README.md` with connection configuration
42. Create architecture diagram showing WebSocket flow
43. Run backend tests: `pytest backend/tests/ -v`
44. Run frontend tests: `npm run test`
45. Run linting: `ruff check backend/` and `npm run lint`
46. Commit: "feat: implement Phase 3 WebSocket integration for real-time streaming"

### Verification Criteria (Phase 3 Complete)
- [ ] Backend WebSocket server accepts connections on `/ws`
- [ ] Frontend connects to backend and establishes WebSocket
- [ ] Live audio from microphone is transcribed in real-time
- [ ] System audio (Discord, music) is included in transcription
- [ ] Speaker diarization labels appear in transcript
- [ ] User can rename speakers in UI
- [ ] Connection status indicator shows "Connected" / "Disconnected"
- [ ] Disconnection → reconnection works without data loss (ring buffer)
- [ ] End-to-end latency is 2-4 seconds (meets target)
- [ ] All backend tests pass (`pytest`)
- [ ] All frontend tests pass (`npm run test`)
- [ ] No memory leaks during 30-minute session

---

## Next Steps (Not Part of This Plan)

After Phase 2-3 completion:
- **Phase 4**: Optimization & Polish
  - Prompt engineering for D&D vocabulary (character names, spells)
  - Hallucination guard (detect and filter Whisper repetitions)
  - Docker packaging for easy deployment
  - Performance tuning (INT8 quantization verification)
  - Export to JSON/Markdown/PDF

---

## Notes

- This plan maintains strict TDD: write test → implement → verify → commit
- Phase 2 and Phase 3 are independent but sequential (test audio capture before adding networking)
- Each module is testable in isolation before integration
- Performance benchmarking happens incrementally, not as an afterthought
- Frontend state management uses Zustand for simplicity (can upgrade to Redux if needed)
