# Threshold Analysis Report

**Audio File**: sample_speech_2min.mp3
**Duration**: 120.01s
**Chunk Size**: 500ms
**Diarization**: Disabled

## Configuration Comparison

| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |
|--------|----------|--------|-------|--------------|----------------|---------------------|
| default | 48 | 46 | 184 | 1.50s | 0.617 | 1.50s |
| low_latency | 87 | 46 | 184 | 1.50s | 0.617 | 1.50s |
| high_stability | 41 | 29 | 166 | 2.57s | 0.595 | 2.50s |
| aggressive_vad | 42 | 47 | 183 | 1.44s | 0.593 | 1.50s |
| lenient_vad | 49 | 49 | 190 | 1.35s | 0.633 | 1.50s |
| short_segments | 48 | 48 | 185 | 1.43s | 0.607 | 1.50s |
| long_segments | 59 | 29 | 167 | 2.58s | 0.587 | 1.50s |
| balanced_low_latency | 56 | 46 | 184 | 1.50s | 0.617 | 1.50s |
| fixed_high_stability | 40 | 44 | 182 | 1.55s | 0.571 | 3.00s |
| conversation | 56 | 46 | 184 | 1.49s | 0.614 | 1.50s |
| presentation | 40 | 45 | 189 | 1.60s | 0.604 | 3.00s |
| max_context | 49 | 45 | 183 | 1.55s | 0.617 | 1.50s |
| presentation_fixed | 40 | 44 | 181 | 1.50s | 0.580 | 3.00s |
| conversation_v2 | 56 | 46 | 184 | 1.49s | 0.614 | 1.50s |
| ultra_responsive | 58 | 46 | 184 | 1.50s | 0.617 | 1.50s |
| ultra_context | 49 | 45 | 183 | 1.55s | 0.617 | 1.50s |
| quality_responsive | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| qr_segment_7s | 60 | 45 | 183 | 1.52s | 0.570 | 1.50s |
| qr_segment_6s | 60 | 46 | 184 | 1.46s | 0.576 | 1.50s |
| qr_interim_5s | 58 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| qr_fast_flush | 61 | 44 | 181 | 1.50s | 0.580 | 1.50s |
| qr_silence_03 | 61 | 44 | 182 | 1.55s | 0.571 | 1.50s |
| optimal_candidate | 57 | 45 | 182 | 1.46s | 0.579 | 1.50s |

## Detailed Results

### default
**Description**: Baseline configuration with default values

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 48
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.50s
- Average Confidence: 0.617
- Processing Time: 114.05s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is is an...
```

### low_latency
**Description**: Minimize time to first interim, faster response

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.1s
- Max Segment Duration: 5.0s
- Interim Interval: 0.5s

**Metrics**:
- Total Interim Updates: 87
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.50s
- Average Confidence: 0.617
- Processing Time: 149.90s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is is an...
```

### high_stability
**Description**: Prioritize accurate finals over interim speed

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.6s
- Max Segment Duration: 10.0s
- Interim Interval: 2.5s

**Metrics**:
- Total Interim Updates: 41
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 29
- Total Words: 166
- Average Segment Duration: 2.57s
- Average Confidence: 0.595
- Processing Time: 53.22s

**Transcript Preview** (first 200 chars):
```
well why don't you what's your natural or your passive perception. It is 16. 16. Okay. Sweet. Yeah. Uh, I would say that with your passive perception, you you realize that the scream. in there is anot...
```

### aggressive_vad
**Description**: Higher threshold, fewer false positives

**Key Config Values**:
- VAD Threshold: 0.7
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 42
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 47
- Total Words: 183
- Average Segment Duration: 1.44s
- Average Confidence: 0.593
- Processing Time: 97.29s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you really... I realize that the screaming in there i...
```

### lenient_vad
**Description**: Lower threshold, capture soft speech

**Key Config Values**:
- VAD Threshold: 0.3
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 49
- Total Words: 190
- Average Segment Duration: 1.35s
- Average Confidence: 0.633
- Processing Time: 142.30s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is is an...
```

### short_segments
**Description**: More frequent finalization

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 3.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 48
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 48
- Total Words: 185
- Average Segment Duration: 1.43s
- Average Confidence: 0.607
- Processing Time: 108.46s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screen. in there is is anot...
```

### long_segments
**Description**: Fewer, longer segments

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.8s
- Max Segment Duration: 15.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 59
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 29
- Total Words: 167
- Average Segment Duration: 2.58s
- Average Confidence: 0.587
- Processing Time: 59.42s

**Transcript Preview** (first 200 chars):
```
well why don't you what's your natural or your passive perception. It is 16. 16. Okay, sweet. Yeah, I would say that with your passive perception, you you realize that the screaming in there is is ano...
```

### balanced_low_latency
**Description**: Fast interims without garbled text (fix low_latency)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 5.0s
- Interim Interval: 0.75s

**Metrics**:
- Total Interim Updates: 56
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.50s
- Average Confidence: 0.617
- Processing Time: 115.20s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is is an...
```

### fixed_high_stability
**Description**: High confidence without content loss (fix high_stability)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 40
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 56.33s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### conversation
**Description**: Optimized for back-and-forth dialogue

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.15s
- Max Segment Duration: 4.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 56
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.49s
- Average Confidence: 0.614
- Processing Time: 108.32s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you you realize that the screaming in there is a...
```

### presentation
**Description**: Long-form speech with quality focus

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.5s
- Max Segment Duration: 12.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 40
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 189
- Average Segment Duration: 1.60s
- Average Confidence: 0.604
- Processing Time: 81.58s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### max_context
**Description**: Test if larger interim window improves accuracy

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 8.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 183
- Average Segment Duration: 1.55s
- Average Confidence: 0.617
- Processing Time: 104.82s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### presentation_fixed
**Description**: Presentation quality with faster flush (fix content loss)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.5s
- Max Segment Duration: 12.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 40
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 181
- Average Segment Duration: 1.50s
- Average Confidence: 0.580
- Processing Time: 66.34s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### conversation_v2
**Description**: Conversation with 0.2s silence (vs 0.15)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 4.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 56
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.49s
- Average Confidence: 0.614
- Processing Time: 119.82s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you you realize that the screaming in there is a...
```

### ultra_responsive
**Description**: Test if 0.6s interim_interval works

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 5.0s
- Interim Interval: 0.6s

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.50s
- Average Confidence: 0.617
- Processing Time: 106.74s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is is an...
```

### ultra_context
**Description**: Test 8s max_interim_duration for quality

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 10.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 49
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 183
- Average Segment Duration: 1.55s
- Average Confidence: 0.617
- Processing Time: 78.61s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### quality_responsive
**Description**: High quality with 1.0s interim interval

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
- Processing Time: 64.70s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### qr_segment_7s
**Description**: quality_responsive with 7s max segment

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 7.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 60
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 183
- Average Segment Duration: 1.52s
- Average Confidence: 0.570
- Processing Time: 76.77s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### qr_segment_6s
**Description**: quality_responsive with 6s max segment

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 6.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 60
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 46
- Total Words: 184
- Average Segment Duration: 1.46s
- Average Confidence: 0.576
- Processing Time: 76.02s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you you realize that the screaming in there is i...
```

### qr_interim_5s
**Description**: quality_responsive with 5s max_interim_duration

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 78.42s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### qr_fast_flush
**Description**: quality_responsive with 1.5s inactivity timeout

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 181
- Average Segment Duration: 1.50s
- Average Confidence: 0.580
- Processing Time: 83.02s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### qr_silence_03
**Description**: quality_responsive with 0.3s silence threshold

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 61
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 182
- Average Segment Duration: 1.55s
- Average Confidence: 0.571
- Processing Time: 66.85s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

### optimal_candidate
**Description**: Best combination of all learnings

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.35s
- Max Segment Duration: 7.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 57
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 45
- Total Words: 182
- Average Segment Duration: 1.46s
- Average Confidence: 0.579
- Processing Time: 78.45s

**Transcript Preview** (first 200 chars):
```
Well, why don't you What's your... natural or your your passive perception. It is 16. 16. Okay, sweet. Yeah. I would say that. your passive perception, you realize that the screaming in there is anoth...
```

## Recommendations

Based on the analysis:

- **Fastest Interim Response**: default (1.50s)
- **Best Coverage**: lenient_vad (190 words)
- **Highest Confidence**: lenient_vad (0.633)
- **Fewest Hallucinations**: default (0)

## Non-Customizable Factors

The following pipeline factors are hardcoded and cannot be configured:

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |
| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |
