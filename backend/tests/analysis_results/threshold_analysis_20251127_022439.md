# Threshold Analysis Report

**Audio File**: sample_speech.mp3
**Duration**: 16.69s
**Chunk Size**: 500ms
**Diarization**: Disabled

## Configuration Comparison

| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |
|--------|----------|--------|-------|--------------|----------------|---------------------|
| default | 11 | 6 | 61 | 2.38s | 0.768 | 1.50s |
| low_latency | 27 | 6 | 61 | 2.38s | 0.768 | 1.00s |
| high_stability | 5 | 2 | 39 | 4.99s | 0.842 | 2.50s |
| aggressive_vad | 11 | 6 | 61 | 2.38s | 0.768 | 1.50s |
| lenient_vad | 11 | 6 | 61 | 2.38s | 0.768 | 1.50s |
| short_segments | 6 | 5 | 60 | 2.86s | 0.701 | 1.50s |
| long_segments | 10 | 4 | 61 | 3.75s | 0.779 | 1.50s |
| balanced_low_latency | 15 | 6 | 61 | 2.38s | 0.768 | 1.00s |
| fixed_high_stability | 8 | 4 | 65 | 3.99s | 0.806 | 2.00s |
| conversation | 14 | 4 | 64 | 3.97s | 0.726 | 1.00s |
| presentation | 7 | 3 | 49 | 3.99s | 0.860 | 2.00s |
| max_context | 14 | 4 | 65 | 3.99s | 0.806 | 1.50s |

## Detailed Results

### default
**Description**: Baseline configuration with default values

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 11
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 6
- Total Words: 61
- Average Segment Duration: 2.38s
- Average Confidence: 0.768
- Processing Time: 6.61s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life. ...
```

### low_latency
**Description**: Minimize time to first interim, faster response

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.1s
- Max Segment Duration: 5.0s
- Interim Interval: 0.5s

**Metrics**:
- Total Interim Updates: 27
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 6
- Total Words: 61
- Average Segment Duration: 2.38s
- Average Confidence: 0.768
- Processing Time: 14.17s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life. ...
```

### high_stability
**Description**: Prioritize accurate finals over interim speed

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.6s
- Max Segment Duration: 10.0s
- Interim Interval: 2.5s

**Metrics**:
- Total Interim Updates: 5
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 2
- Total Words: 39
- Average Segment Duration: 4.99s
- Average Confidence: 0.842
- Processing Time: 4.23s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully, just like in real life....
```

### aggressive_vad
**Description**: Higher threshold, fewer false positives

**Key Config Values**:
- VAD Threshold: 0.7
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 11
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 6
- Total Words: 61
- Average Segment Duration: 2.38s
- Average Confidence: 0.768
- Processing Time: 6.62s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life. ...
```

### lenient_vad
**Description**: Lower threshold, capture soft speech

**Key Config Values**:
- VAD Threshold: 0.3
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 11
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 6
- Total Words: 61
- Average Segment Duration: 2.38s
- Average Confidence: 0.768
- Processing Time: 6.60s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life. ...
```

### short_segments
**Description**: More frequent finalization

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 3.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 6
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 5
- Total Words: 60
- Average Segment Duration: 2.86s
- Average Confidence: 0.701
- Processing Time: 8.29s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold, so in order for that gold to be interesting and useful for players. have to make sure they have opportunities to spend it meaningfully. Just like in real life, you ...
```

### long_segments
**Description**: Fewer, longer segments

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.8s
- Max Segment Duration: 15.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 10
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 61
- Average Segment Duration: 3.75s
- Average Confidence: 0.779
- Processing Time: 7.66s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

### balanced_low_latency
**Description**: Fast interims without garbled text (fix low_latency)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 5.0s
- Interim Interval: 0.75s

**Metrics**:
- Total Interim Updates: 15
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 6
- Total Words: 61
- Average Segment Duration: 2.38s
- Average Confidence: 0.768
- Processing Time: 9.04s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life. ...
```

### fixed_high_stability
**Description**: High confidence without content loss (fix high_stability)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 8
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 5.76s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### conversation
**Description**: Optimized for back-and-forth dialogue

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.15s
- Max Segment Duration: 4.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 14
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 64
- Average Segment Duration: 3.97s
- Average Confidence: 0.726
- Processing Time: 10.10s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interested. and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

### presentation
**Description**: Long-form speech with quality focus

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.5s
- Max Segment Duration: 12.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 7
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 3
- Total Words: 49
- Average Segment Duration: 3.99s
- Average Confidence: 0.860
- Processing Time: 5.53s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend it meaningfully. Just like in real life, ...
```

### max_context
**Description**: Test if larger interim window improves accuracy

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 8.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 14
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 4
- Total Words: 65
- Average Segment Duration: 3.99s
- Average Confidence: 0.806
- Processing Time: 7.12s

**Transcript Preview** (first 200 chars):
```
going to end up with a lot of gold. So in order for that gold to be interesting and useful for players, you have to make sure they have opportunities to spend. it meaningfully. Just like in real life,...
```

## Recommendations

Based on the analysis:

- **Fastest Interim Response**: low_latency (1.00s)
- **Best Coverage**: fixed_high_stability (65 words)
- **Highest Confidence**: presentation (0.860)
- **Fewest Hallucinations**: default (0)

## Non-Customizable Factors

The following pipeline factors are hardcoded and cannot be configured:

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |
| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |
