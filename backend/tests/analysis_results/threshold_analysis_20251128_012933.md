# Threshold Analysis Report

**Audio File**: sample_speech_2min.mp3
**Duration**: 120.01s
**Chunk Size**: 500ms
**Diarization**: Disabled

## Configuration Comparison

| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |
|--------|----------|--------|-------|--------------|----------------|---------------------|
| baseline_quality_responsive | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_start_to_quality_mode_5s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_start_to_high_quality_5s | 62 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_start_to_max_accuracy_5s | 58 | 66 | 193 | 1.17s | 0.574 | 1.50s |
| phased_fast_start_to_long_context_5s | 61 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_ultra_fast_to_quality_mode_5s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_ultra_fast_to_high_quality_5s | 62 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_ultra_fast_to_max_accuracy_5s | 58 | 66 | 193 | 1.17s | 0.574 | 1.50s |
| phased_ultra_fast_to_long_context_5s | 61 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_balanced_start_to_quality_mode_5s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_balanced_start_to_high_quality_5s | 62 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_balanced_start_to_max_accuracy_5s | 58 | 66 | 193 | 1.17s | 0.574 | 1.50s |
| phased_balanced_start_to_long_context_5s | 61 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_to_quality_3.0s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_to_quality_4.0s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_to_quality_6.0s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| phased_fast_to_quality_7.0s | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |

## Detailed Results

### baseline_quality_responsive
**Description**: Baseline: quality_responsive (single config)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 95.00s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_start_to_quality_mode_5s
**Description**: fast_start -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 93.91s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_start_to_high_quality_5s
**Description**: fast_start -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 62
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 89.63s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_start_to_max_accuracy_5s
**Description**: fast_start -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 66
- Total Words: 193
- Average Segment Duration: 1.17s
- Average Confidence: 0.574
- Processing Time: 96.09s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_start_to_long_context_5s
**Description**: fast_start -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 65.23s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_ultra_fast_to_quality_mode_5s
**Description**: ultra_fast -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 54.08s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_ultra_fast_to_high_quality_5s
**Description**: ultra_fast -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 62
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 50.47s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_ultra_fast_to_max_accuracy_5s
**Description**: ultra_fast -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 66
- Total Words: 193
- Average Segment Duration: 1.17s
- Average Confidence: 0.574
- Processing Time: 54.39s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_ultra_fast_to_long_context_5s
**Description**: ultra_fast -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 49.96s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_balanced_start_to_quality_mode_5s
**Description**: balanced_start -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 54.06s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_balanced_start_to_high_quality_5s
**Description**: balanced_start -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 62
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 51.50s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_balanced_start_to_max_accuracy_5s
**Description**: balanced_start -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 66
- Total Words: 193
- Average Segment Duration: 1.17s
- Average Confidence: 0.574
- Processing Time: 53.91s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_balanced_start_to_long_context_5s
**Description**: balanced_start -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 50.06s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_to_quality_3.0s
**Description**: fast_start -> quality_mode at 3.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 54.06s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_to_quality_4.0s
**Description**: fast_start -> quality_mode at 4.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 54.04s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_to_quality_6.0s
**Description**: fast_start -> quality_mode at 6.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 53.55s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### phased_fast_to_quality_7.0s
**Description**: fast_start -> quality_mode at 7.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 54.51s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

## Recommendations

Based on the analysis:

- **Fastest Interim Response**: baseline_quality_responsive (1.50s)
- **Best Coverage**: baseline_quality_responsive (198 words)
- **Highest Confidence**: baseline_quality_responsive (0.579)
- **Fewest Hallucinations**: baseline_quality_responsive (0)

## Non-Customizable Factors

The following pipeline factors are hardcoded and cannot be configured:

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |
| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |
