# Current Focus: Transcription Threshold Analysis Test Script

## Context

**Goal**: Create a self-contained Python test file that executes multiple transcription tests using the sample speech MP3 file, varying customizable pipeline thresholds to analyze their effects on interim processing and final transcript generation.

**Why This Matters**:
- Understanding how different threshold combinations affect transcription quality and responsiveness
- Identifying optimal configurations for different use cases (low latency vs accuracy)
- Discovering non-obvious interactions between parameters
- Establishing baseline metrics for future optimization

**Sample Audio**: `frontend/public/sample_speech.mp3`

**Analysis Focus**:
1. **Interim Activity**: Frequency, timing, and content of interim updates
2. **Final Transcript Quality**: Accuracy, completeness, hallucination detection
3. **Transition Behavior**: How interim → final transitions behave under different configs
4. **Non-customizable Factors**: Context retention (200ms), minimum interim duration (0.5s), VAD buffer requirements (8000 samples)

---

## Parameters Under Test

### Customizable Parameters (via PipelineConfig)

| Parameter | Default | Range | Impact on Interim/Final |
|-----------|---------|-------|-------------------------|
| `vad_threshold` | 0.5 | 0.0-1.0 | Higher = fewer false triggers, may miss soft speech |
| `min_speech_duration_ms` | 250 | 50-1000 | Lower = faster response, more false starts |
| `min_silence_duration_ms` | 200 | 50-500 | Lower = faster segment end detection |
| `min_silence_to_segment` | 0.3 | 0.1-2.0 | **KEY**: Silence to finalize segment |
| `min_speech_duration` | 0.5 | 0.1-3.0 | Minimum speech length for transcription |
| `max_segment_duration` | 5.0 | 2.0-30.0 | **KEY**: Force transcription ceiling |
| `interim_interval` | 1.5 | 0.5-5.0 | **KEY**: Controls interim update frequency |
| `max_interim_duration` | 3.0 | 1.0-10.0 | **KEY**: Caps interim transcription window |
| `inactivity_timeout` | 3.0 | 1.0-10.0 | Flush pending audio after silence |
| `max_buffer_seconds` | 30 | 10-60 | Buffer overflow protection |

### Non-Customizable Pipeline Factors

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | `pipeline.py:514` | Affects continuity between segments |
| Minimum interim audio | 0.5s | `pipeline.py:662` | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | `pipeline.py:336` | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | `pipeline.py:375` | Won't send interim for very short speech |
| Timestamp clamping | Yes | `pipeline.py:497-501` | Prevents timestamp overflow |

---

## Plan

### Step 1: Create Test File Structure
**Goal**: Self-contained script with clear organization

**File**: `backend/tests/test_threshold_analysis.py`

**Structure**:
```python
# Imports and setup
# Test configurations (presets to test)
# Audio loading utilities
# Streaming simulation (chunk audio like real-time)
# Metrics collection classes
# Analysis runner
# Results reporting
# Main execution
```

---

### Step 2: Define Test Configurations
**Goal**: Create meaningful configuration presets for comparison

**Configurations to test**:
1. **Default** - Baseline configuration
2. **Low Latency** - Minimize time to first interim
   - `interim_interval=0.5`, `min_silence_to_segment=0.1`, `max_interim_duration=1.0`
3. **High Stability** - Prioritize accurate finals over interim speed
   - `interim_interval=2.5`, `min_silence_to_segment=0.6`, `max_segment_duration=10.0`
4. **Aggressive VAD** - Higher threshold, fewer false positives
   - `vad_threshold=0.7`, `min_speech_duration_ms=350`
5. **Lenient VAD** - Lower threshold, capture soft speech
   - `vad_threshold=0.3`, `min_speech_duration_ms=150`
6. **Short Segments** - More frequent finalization
   - `max_segment_duration=3.0`, `min_silence_to_segment=0.2`
7. **Long Segments** - Fewer, longer segments
   - `max_segment_duration=15.0`, `min_silence_to_segment=0.8`

---

### Step 3: Implement Audio Streaming Simulation
**Goal**: Simulate real-time audio streaming from MP3 file

**Approach**:
- Load MP3 with librosa at 16kHz mono
- Chunk into fixed-size pieces (e.g., 500ms chunks = 8000 samples)
- Feed chunks to pipeline with realistic timing delays (optional)
- Track exact sample positions for timestamp verification

**Chunk sizes to test**:
- 250ms (4000 samples) - Fast streaming
- 500ms (8000 samples) - Default WebSocket behavior
- 1000ms (16000 samples) - Slower, larger chunks

---

### Step 4: Implement Metrics Collection
**Goal**: Capture detailed metrics for analysis

**Metrics to track**:

**Per-interim update**:
- Session time when interim sent
- Audio duration transcribed
- Word count
- Confidence scores
- Repetition detection (hallucination indicator)

**Per-final segment**:
- Session time when finalized
- Full text
- Speaker ID
- Confidence
- Duration
- Whether it replaced/extended an interim

**Aggregate metrics**:
- Total interim updates
- Total final segments
- Average time from speech start to first interim
- Average time from speech end to final
- Word Error Rate (if ground truth available)
- Repetition/hallucination count

---

### Step 5: Implement Analysis Runner
**Goal**: Execute all configurations and collect results

**Runner responsibilities**:
1. Initialize pipeline with configuration
2. Reset pipeline between runs
3. Feed audio chunks
4. Capture all interim and final outputs
5. Calculate metrics
6. Store results for comparison

---

### Step 6: Implement Results Reporting
**Goal**: Generate human-readable analysis report

**Report sections**:
1. **Configuration Summary** - What was tested
2. **Per-Config Results** - Detailed metrics for each config
3. **Comparison Table** - Side-by-side key metrics
4. **Recommendations** - Which config for which use case
5. **Non-customizable Observations** - Notes on hardcoded factors

**Output formats**:
- Console summary
- JSON file (for programmatic analysis)
- Markdown table (for documentation)

---

### Step 7: Add Hardcoded Factor Analysis
**Goal**: Document impact of non-customizable parameters

**Analysis points**:
1. **Context samples (200ms)**: Does this affect cross-segment continuity?
2. **Minimum interim (0.5s)**: Are we missing early speech feedback?
3. **VAD minimum (0.5s)**: Impact on responsiveness
4. **Speech threshold for interim (1.0s)**: Should this be configurable?

**Potential optimization suggestions** (for future work):
- Consider making context samples configurable
- Consider lowering minimum interim audio
- Document ideal chunk size for different scenarios

---

### Step 8: Add Ground Truth Comparison (Optional)
**Goal**: If sample_speech.mp3 has known transcript, compare accuracy

**Metrics**:
- Word Error Rate (WER) per configuration
- Character Error Rate (CER)
- Segment boundary accuracy

---

## Files to Create

| File | Purpose |
|------|---------|
| `backend/tests/test_threshold_analysis.py` | Main analysis script |
| `backend/tests/analysis_results/` | Output directory for results |

## Files to Reference (Read-Only)

| File | Purpose |
|------|---------|
| `backend/src/pipeline.py` | Pipeline implementation |
| `backend/src/types.py` | PipelineConfig dataclass |
| `backend/src/vad.py` | VAD implementation |
| `frontend/public/sample_speech.mp3` | Test audio |

---

## External Dependencies

**Existing** (already in requirements.txt):
- `numpy`
- `librosa` (for MP3 loading)
- `faster-whisper`
- `torch` (for VAD)

**No new dependencies required**

---

## Execution Flow

```
1. Load sample_speech.mp3
2. Convert to 16kHz mono float32
3. For each configuration:
   a. Reset pipeline
   b. Apply configuration
   c. Chunk audio into stream
   d. Feed chunks, capture outputs
   e. Calculate metrics
4. Generate comparison report
5. Output results to console and file
```

---

## Success Criteria

Phase is COMPLETE when:
- [ ] Script runs without errors
- [ ] All 7 configurations tested
- [ ] Interim and final metrics captured correctly
- [ ] Comparison table generated
- [ ] Non-customizable factors documented
- [ ] JSON results saved for future reference
- [ ] Recommendations provided based on data

---

## Risk Assessment

### Low Risk
- Script is self-contained, no production impact
- Uses existing pipeline without modification

### Medium Risk
- GPU memory usage if running multiple configs rapidly
  - Mitigation: Reuse single pipeline instance, just reconfigure
- MP3 loading may require ffmpeg
  - Mitigation: Document ffmpeg requirement

### High Risk
None identified - this is a read-only analysis tool

---

## Approval Required

**This plan proposes**:
- 1 new test file created
- No modifications to production code
- ~300-400 lines of new Python code
- Output: Console report + JSON file

**Next step**: Once approved, proceed with **Step 1** (Create Test File Structure).
