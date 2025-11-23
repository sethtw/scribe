# Current Focus: Bootstrap Phase 1 - Inference Engine Foundation

## Context
We are at the initial development stage of **Session Scribe**, a real-time D&D transcription and speaker diarization system. The project has:
- A Vite React TypeScript frontend (boilerplate only - no audio capture yet)
- An empty backend directory (no Python implementation yet)
- Comprehensive architectural documentation defining the full stack
- A clear development plan structured in 4 phases

**Current Objective**: Establish the backend inference engine as the foundation, following the TDD mandate from our constitution.

## Why Phase 1 First?
Per the development_plan.md, we must build the backend inference engine before the frontend audio capture. This is because:
1. We need to validate that the AI pipeline (VAD + ASR + Diarization) works correctly on reference audio files before accepting live streams
2. The backend defines the WebSocket message protocol that the frontend will consume
3. Performance benchmarking of the ML models must happen before committing to real-time streaming architecture

## Plan: Phase 1 - Inference Engine (Backend Core)

### Risk Assessment
- **GPU Availability**: Must detect CUDA and gracefully degrade to CPU/smaller models
- **Model Download Latency**: First run will download multi-GB models; need clear user communication
- **VRAM Constraints**: RTX 3060 (12GB) is the target; must use INT8 quantization for large-v2

### External Dependencies
1. Python 3.10+ with pip
2. CUDA Toolkit (if GPU available)
3. PyTorch with CUDA support
4. faster-whisper (CTranslate2)
5. silero-vad
6. diart + pyannote.audio
7. FastAPI + uvicorn
8. numpy, scipy

### File Creation Checklist

#### 1. Environment Setup
- [ ] Create `backend/requirements.txt` (pin versions for reproducibility)
- [ ] Create `backend/.python-version` (specify 3.10+)
- [ ] Create `backend/README.md` (installation instructions)
- [ ] Create `backend/.gitignore` (exclude models cache, __pycache__)

#### 2. Project Structure
- [ ] Create `backend/src/` (main source directory)
- [ ] Create `backend/src/__init__.py`
- [ ] Create `backend/src/config.py` (model paths, device selection, hyperparameters)
- [ ] Create `backend/tests/` (TDD mandate)
- [ ] Create `backend/tests/__init__.py`

#### 3. Core Type Definitions (Type Safety Mandate)
- [ ] Create `backend/src/types.py`
  - Define `TranscriptSegment` dataclass (start, end, text, confidence)
  - Define `SpeakerSegment` dataclass (start, end, speaker_id)
  - Define `AlignedSegment` dataclass (combines transcript + speaker)
  - Define `AudioChunk` TypedDict (numpy array + metadata)

#### 4. Test-First: VAD Module (Task 1.2)
- [ ] Create `backend/tests/test_vad.py`
  - Test case: `test_silence_detection()` (feed pure silence, expect no speech)
  - Test case: `test_speech_detection()` (feed sample speech, expect speech segments)
  - Test case: `test_noise_rejection()` (feed white noise, expect no speech)
- [ ] Create `backend/src/vad.py` (Silero VAD wrapper)
  - Class `SileroVAD`
  - Method `detect_speech(audio: np.ndarray) -> List[Tuple[float, float]]`
  - Method `is_silence(audio: np.ndarray, threshold: float = 0.5) -> bool`

#### 5. Test-First: ASR Module (Task 1.3)
- [ ] Create `backend/tests/test_asr.py`
  - Test case: `test_transcribe_simple_phrase()` (known audio ’ expected text)
  - Test case: `test_fantasy_vocabulary()` (audio with "Tiefling" ’ correct transcription)
  - Test case: `test_rtf_benchmark()` (measure Real-Time Factor on dev machine)
- [ ] Create `backend/src/asr.py` (Faster-Whisper wrapper)
  - Class `WhisperASR`
  - Method `transcribe(audio: np.ndarray, initial_prompt: str = "") -> List[TranscriptSegment]`
  - Method `get_model_info() -> dict` (device, compute_type, vram_usage)

#### 6. Test-First: Diarization Module (Task 1.4)
- [ ] Create `backend/tests/test_diarization.py`
  - Test case: `test_single_speaker()` (mono audio ’ single speaker_id throughout)
  - Test case: `test_speaker_change_detection()` (two speakers ’ correct boundaries)
  - Test case: `test_streaming_consistency()` (incremental clustering maintains speaker IDs)
- [ ] Create `backend/src/diarization.py` (Diart wrapper)
  - Class `StreamingDiarizer`
  - Method `process_chunk(audio: np.ndarray) -> List[SpeakerSegment]`
  - Method `reset_session()` (clear speaker memory)

#### 7. Test-First: Alignment Logic (Task 1.4 Challenge)
- [ ] Create `backend/tests/test_alignment.py`
  - Test case: `test_simple_alignment()` (transcript overlaps single speaker 100%)
  - Test case: `test_voting_mechanism()` (transcript spans two speakers, majority wins)
  - Test case: `test_overlap_flagging()` (detect when multiple speakers active)
- [ ] Create `backend/src/alignment.py`
  - Function `align_transcript_with_speakers(transcript_segments, speaker_segments) -> List[AlignedSegment]`
  - Function `calculate_overlap_duration(seg1, seg2) -> float`

#### 8. Integration Module
- [ ] Create `backend/src/pipeline.py`
  - Class `InferencePipeline`
  - Method `process_audio_file(file_path: str, initial_prompt: str = "") -> List[AlignedSegment]`
  - Orchestrates: File Load ’ VAD Filter ’ ASR ’ Diarization ’ Alignment
  - Should use threading for non-blocking ASR

#### 9. CLI Tool for Testing
- [ ] Create `backend/src/cli.py` (argparse-based)
  - Command: `python -m src.cli transcribe <audio_file> --prompt "D&D session"`
  - Should output JSON with aligned segments
  - Should print performance stats (RTF, VRAM usage)

#### 10. Documentation
- [ ] Update `backend/README.md` with:
  - Hardware requirements table (GPU vs CPU benchmarks)
  - Installation steps (CUDA, pip install)
  - Usage examples (CLI command)
  - Troubleshooting (common CUDA errors)

### Implementation Order (Atomic Steps)

**Step 1: Foundation**
1. Create directory structure
2. Write `requirements.txt` with pinned versions
3. Write `types.py` with all dataclasses (no implementation yet)
4. Write `config.py` with device detection logic (CUDA fallback)

**Step 2: VAD (Fastest to Implement)**
5. Write `test_vad.py` (failing tests for silence/speech detection)
6. Implement `vad.py` to pass tests
7. Run `pytest tests/test_vad.py` ’ verify all pass

**Step 3: ASR (Core Feature)**
8. Write `test_asr.py` (failing tests for transcription)
9. Implement `asr.py` with Faster-Whisper integration
10. Run benchmark test to get RTF on dev machine
11. Verify tests pass

**Step 4: Diarization (Complex)**
12. Write `test_diarization.py` (failing tests for speaker detection)
13. Implement `diarization.py` with Diart streaming
14. Verify incremental clustering works correctly
15. Verify tests pass

**Step 5: Alignment (Integration)**
16. Write `test_alignment.py` (failing tests for temporal alignment)
17. Implement `alignment.py` with voting mechanism
18. Handle edge cases (overlap detection)
19. Verify tests pass

**Step 6: Integration**
20. Write `pipeline.py` (orchestrates all modules)
21. Write `cli.py` (end-to-end test via command line)
22. Test with reference audio files (e.g., download D&D podcast clips)

**Step 7: Documentation**
23. Write installation guide
24. Document performance results
25. Commit with message: "feat: implement Phase 1 inference engine with TDD"

### Verification Criteria
Before marking Phase 1 complete:
- [ ] All tests pass (`pytest backend/tests/`)
- [ ] CLI tool can process a 30-second audio file and output correct JSON
- [ ] RTF < 1.0 on target hardware (real-time capable)
- [ ] Model gracefully degrades if no GPU detected
- [ ] Code passes linting (`ruff check backend/`)

### Next Steps (Not Part of This Plan)
After Phase 1 completion, we will proceed to:
- **Phase 2**: Frontend audio capture (Web Audio API mixing)
- **Phase 3**: WebSocket integration (connect frontend to backend)
- **Phase 4**: UI polish and fantasy vocabulary tuning

---

## Notes
- This plan follows strict TDD: write failing test ’ implement ’ verify ’ commit
- Type safety is enforced via `types.py` dataclasses
- Each module is isolated and testable independently before integration
- Performance benchmarking happens during implementation, not after
