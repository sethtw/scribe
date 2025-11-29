# Threshold Analysis Report

**Audio File**: sample_speech.mp3
**Duration**: 16.69s
**Chunk Size**: 500ms
**Diarization**: Disabled

## Configuration Comparison

| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |
|--------|----------|--------|-------|--------------|----------------|---------------------|
| baseline_quality_responsive | 16 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_fast_start_to_quality_mode_5s | 16 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_fast_start_to_high_quality_5s | 14 | 2 | 39 | 4.99s | 0.842 | 1.00s |
| phased_fast_start_to_max_accuracy_5s | 11 | 3 | 49 | 3.99s | 0.860 | 1.00s |
| phased_fast_start_to_long_context_5s | 13 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_ultra_fast_to_quality_mode_5s | 20 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_ultra_fast_to_high_quality_5s | 18 | 2 | 39 | 4.99s | 0.842 | 1.00s |
| phased_ultra_fast_to_max_accuracy_5s | 16 | 3 | 49 | 3.99s | 0.860 | 1.00s |
| phased_ultra_fast_to_long_context_5s | 19 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_balanced_start_to_quality_mode_5s | 17 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_balanced_start_to_high_quality_5s | 15 | 2 | 39 | 4.99s | 0.842 | 1.00s |
| phased_balanced_start_to_max_accuracy_5s | 12 | 3 | 49 | 3.99s | 0.860 | 1.00s |
| phased_balanced_start_to_long_context_5s | 14 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_fast_to_quality_3.0s | 16 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_fast_to_quality_4.0s | 16 | 4 | 65 | 3.99s | 0.806 | 1.00s |
| phased_fast_to_quality_6.0s | 16 | 3 | 53 | 4.22s | 0.827 | 1.00s |
| phased_fast_to_quality_7.0s | 16 | 3 | 53 | 4.22s | 0.827 | 1.00s |

## Detailed Results

### baseline_quality_responsive
**Description**: Baseline: quality_responsive (single config)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 9.84s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_fast_start_to_quality_mode_5s
**Description**: fast_start -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 9.96s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_fast_start_to_high_quality_5s
**Description**: fast_start -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 14
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 2
- Total Words: 39
- Average Segment Duration: 4.99s
- Average Confidence: 0.842
- Processing Time: 7.95s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully, just like in real life....
```

### phased_fast_start_to_max_accuracy_5s
**Description**: fast_start -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 11
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 3
- Total Words: 49
- Average Segment Duration: 3.99s
- Average Confidence: 0.860
- Processing Time: 6.38s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

### phased_fast_start_to_long_context_5s
**Description**: fast_start -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 13
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 7.72s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_ultra_fast_to_quality_mode_5s
**Description**: ultra_fast -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 20
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 17.15s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_ultra_fast_to_high_quality_5s
**Description**: ultra_fast -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 18
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 2
- Total Words: 39
- Average Segment Duration: 4.99s
- Average Confidence: 0.842
- Processing Time: 9.03s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully, just like in real life....
```

### phased_ultra_fast_to_max_accuracy_5s
**Description**: ultra_fast -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 3
- Total Words: 49
- Average Segment Duration: 3.99s
- Average Confidence: 0.860
- Processing Time: 8.05s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

### phased_ultra_fast_to_long_context_5s
**Description**: ultra_fast -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 19
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 10.08s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_balanced_start_to_quality_mode_5s
**Description**: balanced_start -> quality_mode at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 17
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 10.01s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_balanced_start_to_high_quality_5s
**Description**: balanced_start -> high_quality at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 15
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 2
- Total Words: 39
- Average Segment Duration: 4.99s
- Average Confidence: 0.842
- Processing Time: 7.88s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully, just like in real life....
```

### phased_balanced_start_to_max_accuracy_5s
**Description**: balanced_start -> max_accuracy at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 12
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 3
- Total Words: 49
- Average Segment Duration: 3.99s
- Average Confidence: 0.860
- Processing Time: 6.69s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

### phased_balanced_start_to_long_context_5s
**Description**: balanced_start -> long_context at 5s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 14
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 7.63s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_fast_to_quality_3.0s
**Description**: fast_start -> quality_mode at 3.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 15.16s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_fast_to_quality_4.0s
**Description**: fast_start -> quality_mode at 4.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 19.29s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### phased_fast_to_quality_6.0s
**Description**: fast_start -> quality_mode at 6.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 3
- Total Words: 53
- Average Segment Duration: 4.22s
- Average Confidence: 0.827
- Processing Time: 16.27s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

### phased_fast_to_quality_7.0s
**Description**: fast_start -> quality_mode at 7.0s

**Key Config Values**:
- VAD Threshold: default
- Min Silence to Segment: defaults
- Max Segment Duration: defaults
- Interim Interval: defaults

**Metrics**:
- Total Interim Updates: 16
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 3
- Total Words: 53
- Average Segment Duration: 4.22s
- Average Confidence: 0.827
- Processing Time: 12.01s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

## Recommendations

Based on the analysis:

- **Fastest Interim Response**: baseline_quality_responsive (1.00s)
- **Best Coverage**: baseline_quality_responsive (65 words)
- **Highest Confidence**: phased_fast_start_to_max_accuracy_5s (0.860)
- **Fewest Hallucinations**: baseline_quality_responsive (0)

## Non-Customizable Factors

The following pipeline factors are hardcoded and cannot be configured:

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |
| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |
