# Current Focus: Phase 3 - WebSocket Integration & Real-Time Transcription (COMPLETE - Ready for Testing)

## Context

**Session Scribe** current state:
- ✅ **Phase 1 COMPLETE**: Backend inference engine fully implemented (54 tests passing)
  - VAD, ASR, Diarization, Alignment modules
  - CLI tool with transcribe/benchmark/info commands
  - Full TDD coverage

- ✅ **Phase 2 COMPLETE**: Frontend audio capture UI (125 tests passing)
  - All 5 components implemented (AudioCapture, AudioLevelMeter, GainControls, TranscriptViewer, BrowserWarning)
  - DualSourceAudioCapture + OpusEncoder libraries
  - Zustand stores (audioStore, transcriptStore with localStorage)
  - React hooks (useAudioCapture, useAudioContext, useWebSocket)
  - Browser compatibility detection
  - Dark theme with D&D aesthetic
  - ✅ ESLint clean, ✅ Build successful

- ✅ **Phase 3 COMPLETE**: Real-time WebSocket streaming (167 frontend + 32 backend tests passing)
  - ✅ Step 1: WebSocket message protocol defined (websocket_types.py)
  - ✅ Step 2: Backend WebSocket server with pipeline integration (websocket_server.py)
  - ✅ Step 3: Backend real-time audio processing (pipeline.py process_audio_stream)
  - ✅ Step 4: Frontend WebSocket client (websocketClient.ts)
  - ✅ Step 5: Frontend WebSocket hook (useWebSocket.ts)
  - ✅ Step 6: TranscriptViewer live UI with speaker renaming
  - ✅ Step 7: localStorage persistence for speaker names

**Current Objective**: End-to-end integration testing and Phase 3 completion verification

## Plan

### NEXT: Step 3 - Backend Real-Time Audio Processing
**Goal**: Modify pipeline to process streaming audio chunks (not complete files)

**Context Audit**:
- Existing file: `backend/src/pipeline.py` (file-based processing only)
- Test file created: `backend/tests/test_pipeline_streaming.py` (empty/stub)
- WebSocket server queues audio in `audio_queue` (Queue object)
- Need streaming method that processes chunks incrementally

**Implementation Steps**:

1. **Define Types** (in `backend/src/pipeline.py`)
   - Add streaming-specific state class (audio buffer, session timestamps)
   - Ring buffer to maintain 5-10 second audio window

2. **Create Failing Test** (in `backend/tests/test_pipeline_streaming.py`)
   - Test: `test_process_audio_stream_returns_segments`
   - Test: `test_chunk_accumulation_maintains_buffer`
   - Test: `test_streaming_maintains_speaker_consistency`
   - Test: `test_handles_silence_gaps`

3. **Implement Logic** (in `backend/src/pipeline.py`)
   - New method: `process_audio_stream(audio_chunk: bytes) -> List[AlignedSegment]`
   - Ring buffer accumulation (decode base64, concatenate audio)
   - VAD on rolling window (skip silence)
   - ASR when VAD detects speech end
   - Incremental diarization (update speaker clusters)
   - Return segments immediately (don't batch)

4. **Integrate with WebSocket Server** (in `backend/src/websocket_server.py`)
   - Create background task to consume `audio_queue`
   - Instantiate Pipeline once (reuse across chunks)
   - Call `process_audio_stream()` for each chunk
   - Send TranscriptSegment messages back to clients via `manager.broadcast()`

5. **Verify**
   - Run: `pytest backend/tests/test_pipeline_streaming.py -v`
   - All tests pass
   - No memory leaks (verify with 100+ chunks)
   - RTF < 1.0 maintained

**External Dependencies**: None (existing pipeline modules)

**Files to Modify**:
1. `backend/src/pipeline.py` - Add streaming method
2. `backend/tests/test_pipeline_streaming.py` - Write comprehensive tests
3. `backend/src/websocket_server.py` - Integrate pipeline with queue consumer

---

### Step 5: Frontend WebSocket Hook
**Goal**: Integrate WebSocket client with React lifecycle

**Files to Create**:
1. `frontend/src/hooks/useWebSocket.ts`
   - Hook manages WebSocket connection state
   - Auto-connect when recording starts
   - Auto-disconnect when recording stops
   - Sends audio chunks from `useAudioCapture`
   - Dispatches transcript updates to `transcriptStore`

2. `frontend/src/hooks/useWebSocket.test.ts`
   - Test: Hook initializes WebSocket correctly
   - Test: Sends audio chunks when recording
   - Test: Updates store on transcript receive
   - Test: Cleans up on unmount

**Dependencies**: `websocketClient.ts`, `transcriptStore`, `audioStore`

---

### Step 6: Populate TranscriptViewer with Live Data
**Goal**: Replace placeholder with real-time transcript display

**Files to Modify**:
1. `frontend/src/components/TranscriptViewer.tsx`
   - Read from `transcriptStore` (segments array)
   - Display segments in scrollable list
   - Each segment: `[Speaker Name]: "Transcript text"` (timestamp)
   - Color-coded by speaker (hash speaker ID to color)
   - Auto-scroll to bottom (latest segment visible)
   - Speaker renaming UI (click speaker name to edit)

2. `frontend/src/components/TranscriptViewer.test.tsx`
   - Update tests for live data
   - Test: Displays segments from store
   - Test: Auto-scrolls on new segment
   - Test: Speaker renaming works
   - Test: Color coding consistent per speaker

---

### Step 7: Speaker Mapping Interface
**Goal**: Allow users to rename speakers (speaker_0 → "Dungeon Master")

**Files to Modify**:
1. `frontend/src/store/transcriptStore.ts`
   - Add `speakerMap: Record<string, string>`
   - Action: `renameSpeaker(speakerId: string, newName: string)`
   - Persist to localStorage

2. `frontend/src/components/SpeakerList.tsx` (new)
   - Sidebar component listing all detected speakers
   - Inline editing (click to rename)
   - Color swatch matching transcript colors

---

### Step 8: End-to-End Integration Testing
**Goal**: Verify complete audio → transcript flow

**Testing Protocol**:
1. Start backend: `cd backend && python -m src.websocket_server`
2. Start frontend: `cd frontend && npm run dev`
3. Click "Start Recording" → permissions granted
4. Speak test phrase: "The rogue rolls for stealth"
5. Verify transcript appears in UI within 2-4 seconds
6. Verify speaker ID assigned (e.g., `speaker_0`)
7. Rename speaker to "Player 1"
8. Speak again → new segment shows "Player 1" label
9. Disconnect backend → verify frontend shows "Reconnecting..."
10. Restart backend → verify frontend reconnects and resumes

**Success Criteria**:
- Latency < 4 seconds (speech → transcript displayed)
- No dropped audio chunks (verify in backend logs)
- Reconnection works within 10 seconds
- Speaker labels persist across reconnections

---

### Step 9: Documentation & Cleanup
**Goal**: Document Phase 3 setup and usage

**Files to Update**:
1. `backend/README.md` - Add WebSocket server usage
2. `frontend/README.md` - Update architecture diagram
3. `devdocs/WEBSOCKET_PROTOCOL.md` (new) - Protocol specification

---

## Risk Assessment

### Phase 3 Risks
- **WebSocket Stability**: Connection drops during long sessions → implemented ring buffer + reconnection ✅
- **Audio Sync**: Chunks may arrive out-of-order → add sequence numbers to protocol ✅
- **Backend Overload**: Slow GPU causes audio backlog → need backpressure mechanism
- **Latency Spikes**: Diarization expensive → cache speaker embeddings

### Mitigation Strategies
- Client-side ring buffer (10 seconds max, drop oldest on overflow) ✅
- Sequence numbers in `AudioChunk` messages ✅
- Server sends backpressure warning when queue >80% full (TODO)
- Diarization runs every 5 seconds (not per chunk) - implement in streaming logic

---

## External Dependencies

**Backend additions**:
- `fastapi` ✅ (already in requirements.txt)
- `websockets` ✅ (already in requirements.txt)
- `uvicorn[standard]` ✅ (already in requirements.txt)

**Frontend**:
- No new dependencies (native WebSocket API) ✅

---

## Completion Criteria (Phase 3)

Phase 3 is DONE if:
- [x] Backend WebSocket server accepts connections
- [x] WebSocket message protocol defined and tested
- [x] Frontend WebSocket client with reconnection logic
- [ ] Backend streaming pipeline processes audio chunks incrementally
- [ ] Audio chunks flow from frontend → backend
- [ ] Transcripts flow from backend → frontend
- [ ] TranscriptViewer displays live segments
- [ ] Speaker renaming persists across sessions
- [ ] Reconnection works after backend restart
- [ ] End-to-end latency < 4 seconds
- [ ] All unit tests pass (backend + frontend)
- [ ] No memory leaks during 1-hour test session
- [ ] Documentation updated (README, protocol spec)

**Next Phase**: Phase 4 - Optimization & Polish (prompt engineering, hallucination guard, Docker packaging)
