# Threshold Analysis Report

**Audio File**: sample_speech_2min.mp3
**Duration**: 120.01s
**Chunk Size**: 500ms
**Diarization**: Disabled

## Configuration Comparison

| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |
|--------|----------|--------|-------|--------------|----------------|---------------------|
| baseline_quality_responsive | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_start_to_quality_mode_5s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_start_to_high_quality_5s | 49 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_start_to_max_accuracy_5s | 41 | 45 | 189 | 1.60s | 0.604 | 1.50s |
| phased_fast_start_to_long_context_5s | 49 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_ultra_fast_to_quality_mode_5s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_ultra_fast_to_high_quality_5s | 49 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_ultra_fast_to_max_accuracy_5s | 41 | 45 | 189 | 1.60s | 0.604 | 1.50s |
| phased_ultra_fast_to_long_context_5s | 49 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_balanced_start_to_quality_mode_5s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_balanced_start_to_high_quality_5s | 49 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_balanced_start_to_max_accuracy_5s | 41 | 45 | 189 | 1.60s | 0.604 | 1.50s |
| phased_balanced_start_to_long_context_5s | 49 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_to_quality_3.0s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_to_quality_4.0s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_to_quality_6.0s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| phased_fast_to_quality_7.0s | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |

## Detailed Results

### baseline_quality_responsive
**Description**: Baseline: quality_responsive (single config)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 29.55s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_start_to_quality_mode_5s
**Description**: fast_start -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 30.11s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_start_to_high_quality_5s
**Description**: fast_start -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 25.20s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_start_to_max_accuracy_5s
**Description**: fast_start -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 41
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 189
- Average Segment Duration: 1.60s
- Average Confidence: 0.604
- Processing Time: 30.42s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_start_to_long_context_5s
**Description**: fast_start -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 25.11s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_ultra_fast_to_quality_mode_5s
**Description**: ultra_fast -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 29.18s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_ultra_fast_to_high_quality_5s
**Description**: ultra_fast -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 25.41s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_ultra_fast_to_max_accuracy_5s
**Description**: ultra_fast -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 41
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 189
- Average Segment Duration: 1.60s
- Average Confidence: 0.604
- Processing Time: 30.41s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_ultra_fast_to_long_context_5s
**Description**: ultra_fast -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 25.81s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_balanced_start_to_quality_mode_5s
**Description**: balanced_start -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 29.54s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_balanced_start_to_high_quality_5s
**Description**: balanced_start -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 25.27s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_balanced_start_to_max_accuracy_5s
**Description**: balanced_start -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 41
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 189
- Average Segment Duration: 1.60s
- Average Confidence: 0.604
- Processing Time: 29.94s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_balanced_start_to_long_context_5s
**Description**: balanced_start -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 25.59s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_to_quality_3.0s
**Description**: fast_start -> quality_mode at 3.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 29.71s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_to_quality_4.0s
**Description**: fast_start -> quality_mode at 4.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 29.63s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_to_quality_6.0s
**Description**: fast_start -> quality_mode at 6.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 30.91s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### phased_fast_to_quality_7.0s
**Description**: fast_start -> quality_mode at 7.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 28.91s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

## Recommendations

Based on the analysis:

- **Fastest Interim Response**: baseline_quality_responsive (1.50s)
- **Best Coverage**: phased_fast_start_to_max_accuracy_5s (189 words)
- **Highest Confidence**: phased_fast_start_to_max_accuracy_5s (0.604)
- **Fewest Hallucinations**: baseline_quality_responsive (0)

## Non-Customizable Factors

The following pipeline factors are hardcoded and cannot be configured:

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |
| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |
