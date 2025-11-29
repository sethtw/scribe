# Active Context

## Current Focus: 30-Second Batch Mode - Whisper Optimal Baseline

### Context

The user is frustrated with transcription accuracy in the current streaming modes (VAD-gated, sliding window). They want to see what Whisper can produce under **optimal conditions** - specifically using Whisper's designed 30-second input window without the complexity of:
- VAD-based segmentation
- Interim updates
- Local Agreement / stability tracking
- Segment deduplication

This serves two purposes:
1. **Quality Baseline**: Establish what's achievable with Whisper under ideal conditions
2. **Diagnostic Tool**: If batch mode is accurate but streaming is not, the problem is in our streaming logic

### Technical Background

Whisper was trained on 30-second audio segments. The current streaming approach:
- **VAD-gated**: Breaks audio at silence boundaries (variable 0.5-10s segments)
- **Sliding window**: 8s window, 2s step (shorter than optimal)

Both add processing layers that can introduce errors:
- Hallucinations on short/silent segments
- Word flipping from stability tracking
- Deduplication false positives

### Plan

#### Phase 1: Add Batch Mode Infrastructure

- [ ] 1. **Add `batch_30s` to valid inference modes** (`backend/src/types.py`)
  - Add `"batch_30s"` to `VALID_INFERENCE_MODES` set
  - Document: "Accumulates 30s of audio before transcription (optimal for Whisper)"

- [ ] 2. **Add batch mode preset to frontend** (`frontend/src/config/pipelinePresets.ts`)
  - Add `batch-30s` preset with:
    ```
    inference_mode: 'batch_30s'
    model_size: 'base.en' (or 'small.en' for better quality)
    device: 'auto'
    compute_type: 'int8'
    ```
  - Description: "30-second batch mode. Optimal Whisper accuracy. High latency (30s)."

- [ ] 3. **Add frontend type for batch_30s** (`frontend/src/types/pipelineConfig.ts`)
  - Add `'batch_30s'` to `VALID_INFERENCE_MODES` array

#### Phase 2: Implement Backend Batch Processing

- [ ] 4. **Add `_process_batch_30s()` method** (`backend/src/pipeline.py`)
  - Wait until audio buffer has 30 seconds (480,000 samples at 16kHz)
  - Transcribe entire 30s window in one call
  - NO interim updates, NO stability tracking
  - Return segments marked as `is_final=True`, `stability="stable"`
  - Clear buffer after transcription

- [ ] 5. **Integrate batch mode in `process_audio_stream()`** (`backend/src/pipeline.py`)
  - Add branch for `self.inference_mode == "batch_30s"`
  - Call `_process_batch_30s()` when buffer reaches 30s
  - Skip all VAD-based logic for this mode

- [ ] 6. **Add flush mechanism for batch mode**
  - Add configurable `batch_timeout` (default 35s) - if no new audio, flush partial buffer
  - Prevents losing trailing audio at end of session

#### Phase 3: Testing & Validation

- [ ] 7. **Write unit tests for batch mode** (`backend/tests/test_pipeline_batch.py`)
  - Test: Accumulates 30s before transcription
  - Test: Returns all segments as stable/final
  - Test: Timeout flushes partial buffer
  - Test: No intermediate outputs before 30s

- [ ] 8. **Add RTF benchmark for batch mode**
  - Compare RTF between batch_30s vs vad_gated vs sliding_window
  - Expected: batch_30s should have lowest RTF (largest chunks = GPU efficiency)

#### Phase 4: Frontend Integration

- [ ] 9. **Add UI indicator for batch mode delay** (`frontend/src/components/`)
  - Show "Accumulating audio... (X/30s)" during buffer fill
  - Different visual treatment since no interim updates

- [ ] 10. **Test end-to-end with preset selection**
  - Select "Batch 30s (Baseline)" preset
  - Record audio and verify 30s delay + high-quality output

### Files to Modify

| File | Changes |
|------|---------|
| `backend/src/types.py` | Add `batch_30s` to `VALID_INFERENCE_MODES` |
| `backend/src/pipeline.py` | Add `_process_batch_30s()`, branch in `process_audio_stream()` |
| `frontend/src/types/pipelineConfig.ts` | Add `'batch_30s'` to inference modes |
| `frontend/src/config/pipelinePresets.ts` | Add batch-30s preset |
| `backend/tests/test_pipeline_batch.py` | New test file for batch mode |

### Dependencies

- No new external dependencies
- Uses existing `WhisperASR.transcribe()` method
- Uses existing WebSocket message types

### Expected Outcomes

1. **Latency**: 30 seconds (by design)
2. **Accuracy**: Should be Whisper's best achievable WER
3. **No word flipping**: Single-pass transcription, no stability logic
4. **Diagnostic value**: If this mode is accurate, streaming logic needs work. If not, the model/audio quality is the issue.

### Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| 30s latency frustrating for users | Clear UI indication, optional preset only |
| Buffer overflow if audio accumulates | Reuse existing `max_buffer_samples` protection |
| Users forget it's running in batch mode | Visual indicator showing buffer fill progress |

---

**Status**: Plan ready for approval
**Next Step**: Implement Phase 1 (types + preset)
