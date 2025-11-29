# Threshold Analysis Report

**Audio File**: sample_speech_2min.mp3
**Duration**: 120.01s
**Chunk Size**: 500ms
**Diarization**: Disabled

## Configuration Comparison

| Config | Interims | Finals | Words | Avg Duration | Avg Confidence | Time to 1st Interim |
|--------|----------|--------|-------|--------------|----------------|---------------------|
| default | 68 | 70 | 199 | 1.01s | 0.594 | 1.50s |
| low_latency | 119 | 70 | 199 | 1.01s | 0.594 | 1.50s |
| high_stability | 67 | 65 | 206 | 1.38s | 0.627 | 2.50s |
| aggressive_vad | 48 | 52 | 170 | 1.18s | 0.575 | 1.50s |
| lenient_vad | 51 | 57 | 196 | 1.11s | 0.663 | 1.50s |
| short_segments | 57 | 56 | 223 | 1.30s | 0.670 | 1.50s |
| long_segments | 83 | 44 | 202 | 1.92s | 0.635 | 1.50s |
| balanced_low_latency | 80 | 70 | 199 | 1.01s | 0.594 | 1.50s |
| fixed_high_stability | 57 | 70 | 198 | 0.99s | 0.579 | 3.00s |
| conversation | 79 | 71 | 208 | 1.07s | 0.571 | 1.50s |
| presentation | 57 | 66 | 193 | 1.17s | 0.574 | 3.00s |
| max_context | 66 | 71 | 196 | 1.02s | 0.553 | 1.50s |
| presentation_fixed | 58 | 65 | 191 | 1.07s | 0.582 | 3.00s |
| conversation_v2 | 79 | 71 | 208 | 1.07s | 0.571 | 1.50s |
| ultra_responsive | 84 | 70 | 199 | 1.01s | 0.594 | 1.50s |
| ultra_context | 66 | 71 | 196 | 1.02s | 0.553 | 1.50s |
| quality_responsive | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| qr_segment_7s | 77 | 66 | 191 | 0.97s | 0.586 | 1.50s |
| qr_segment_6s | 58 | 61 | 271 | 1.08s | 0.596 | 1.50s |
| qr_interim_5s | 74 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| qr_fast_flush | 73 | 65 | 191 | 1.07s | 0.582 | 1.50s |
| qr_silence_03 | 73 | 70 | 198 | 0.99s | 0.579 | 1.50s |
| optimal_candidate | 93 | 73 | 207 | 1.01s | 0.594 | 1.50s |

## Detailed Results

### default
**Description**: Baseline configuration with default values

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 68
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 199
- Average Segment Duration: 1.01s
- Average Confidence: 0.594
- Processing Time: 80.58s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### low_latency
**Description**: Minimize time to first interim, faster response

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.1s
- Max Segment Duration: 5.0s
- Interim Interval: 0.5s

**Metrics**:
- Total Interim Updates: 119
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 199
- Average Segment Duration: 1.01s
- Average Confidence: 0.594
- Processing Time: 131.52s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### high_stability
**Description**: Prioritize accurate finals over interim speed

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.6s
- Max Segment Duration: 10.0s
- Interim Interval: 2.5s

**Metrics**:
- Total Interim Updates: 67
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 65
- Total Words: 206
- Average Segment Duration: 1.38s
- Average Confidence: 0.627
- Processing Time: 77.32s

**Transcript Preview** (first 200 chars):
```
well why don't you what's your natural or your your passive perception it is 16 16 okay sweet yeah uh i would say that with your passive perception you you realize that the scream happening in there i...
```

### aggressive_vad
**Description**: Higher threshold, fewer false positives

**Key Config Values**:
- VAD Threshold: 0.7
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 48
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 52
- Total Words: 170
- Average Segment Duration: 1.18s
- Average Confidence: 0.575
- Processing Time: 95.96s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or you're. Pass or so. It is. It is. 16. 16. Okay, sweet. Yeah. Uh. Uh. I would say that. Your passive perception. You. You. Really. I realize that the screamin...
```

### lenient_vad
**Description**: Lower threshold, capture soft speech

**Key Config Values**:
- VAD Threshold: 0.3
- Min Silence to Segment: 0.3s
- Max Segment Duration: 5.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 51
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 57
- Total Words: 196
- Average Segment Duration: 1.11s
- Average Confidence: 0.663
- Processing Time: 102.99s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### short_segments
**Description**: More frequent finalization

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 3.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 57
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 56
- Total Words: 223
- Average Segment Duration: 1.30s
- Average Confidence: 0.670
- Processing Time: 99.01s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception you you realize that the screen. I...
```

### long_segments
**Description**: Fewer, longer segments

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.8s
- Max Segment Duration: 15.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 83
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 44
- Total Words: 202
- Average Segment Duration: 1.92s
- Average Confidence: 0.635
- Processing Time: 126.42s

**Transcript Preview** (first 200 chars):
```
well why don't you what's your natural or your your passive perception it is 16 16 okay sweet yeah uh i would say that with your passive perception you you realize that the screaming uh in there is uh...
```

### balanced_low_latency
**Description**: Fast interims without garbled text (fix low_latency)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 5.0s
- Interim Interval: 0.75s

**Metrics**:
- Total Interim Updates: 80
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 199
- Average Segment Duration: 1.01s
- Average Confidence: 0.594
- Processing Time: 93.91s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### fixed_high_stability
**Description**: High confidence without content loss (fix high_stability)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 57
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 94.62s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### conversation
**Description**: Optimized for back-and-forth dialogue

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.15s
- Max Segment Duration: 4.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 79
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 71
- Total Words: 208
- Average Segment Duration: 1.07s
- Average Confidence: 0.571
- Processing Time: 75.01s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### presentation
**Description**: Long-form speech with quality focus

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.5s
- Max Segment Duration: 12.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 57
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 66
- Total Words: 193
- Average Segment Duration: 1.17s
- Average Confidence: 0.574
- Processing Time: 84.05s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### max_context
**Description**: Test if larger interim window improves accuracy

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 8.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 66
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 71
- Total Words: 196
- Average Segment Duration: 1.02s
- Average Confidence: 0.553
- Processing Time: 83.48s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### presentation_fixed
**Description**: Presentation quality with faster flush (fix content loss)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.5s
- Max Segment Duration: 12.0s
- Interim Interval: 2.0s

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 65
- Total Words: 191
- Average Segment Duration: 1.07s
- Average Confidence: 0.582
- Processing Time: 86.30s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### conversation_v2
**Description**: Conversation with 0.2s silence (vs 0.15)

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 4.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 79
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 71
- Total Words: 208
- Average Segment Duration: 1.07s
- Average Confidence: 0.571
- Processing Time: 92.30s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### ultra_responsive
**Description**: Test if 0.6s interim_interval works

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.2s
- Max Segment Duration: 5.0s
- Interim Interval: 0.6s

**Metrics**:
- Total Interim Updates: 84
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 199
- Average Segment Duration: 1.01s
- Average Confidence: 0.594
- Processing Time: 86.77s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### ultra_context
**Description**: Test 8s max_interim_duration for quality

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 10.0s
- Interim Interval: 1.5s

**Metrics**:
- Total Interim Updates: 66
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 71
- Total Words: 196
- Average Segment Duration: 1.02s
- Average Confidence: 0.553
- Processing Time: 82.34s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### quality_responsive
**Description**: High quality with 1.0s interim interval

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
- Processing Time: 89.69s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### qr_segment_7s
**Description**: quality_responsive with 7s max segment

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 7.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 77
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 66
- Total Words: 191
- Average Segment Duration: 0.97s
- Average Confidence: 0.586
- Processing Time: 89.13s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

### qr_segment_6s
**Description**: quality_responsive with 6s max segment

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 6.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 58
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 61
- Total Words: 271
- Average Segment Duration: 1.08s
- Average Confidence: 0.596
- Processing Time: 120.45s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception, you you realize that the screamin...
```

### qr_interim_5s
**Description**: quality_responsive with 5s max_interim_duration

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 74
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 91.41s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### qr_fast_flush
**Description**: quality_responsive with 1.5s inactivity timeout

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.4s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 65
- Total Words: 191
- Average Segment Duration: 1.07s
- Average Confidence: 0.582
- Processing Time: 97.40s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### qr_silence_03
**Description**: quality_responsive with 0.3s silence threshold

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.3s
- Max Segment Duration: 8.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 73
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 70
- Total Words: 198
- Average Segment Duration: 0.99s
- Average Confidence: 0.579
- Processing Time: 87.54s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You realize that the screaming in...
```

### optimal_candidate
**Description**: Best combination of all learnings

**Key Config Values**:
- VAD Threshold: 0.5
- Min Silence to Segment: 0.35s
- Max Segment Duration: 7.0s
- Interim Interval: 1.0s

**Metrics**:
- Total Interim Updates: 93
- Interim Repetitions (hallucinations): 0
- Total Final Segments: 73
- Total Words: 207
- Average Segment Duration: 1.01s
- Average Confidence: 0.594
- Processing Time: 79.58s

**Transcript Preview** (first 200 chars):
```
Well, why don't you watch your. Natural or your your passive perception. It is. 16. 16. Okay, sweet. Yeah. Yeah. I would say that. Yeah, but. Your passive perception. You you realize that the screamin...
```

## Recommendations

Based on the analysis:

- **Fastest Interim Response**: default (1.50s)
- **Best Coverage**: qr_segment_6s (271 words)
- **Highest Confidence**: short_segments (0.670)
- **Fewest Hallucinations**: default (0)

## Non-Customizable Factors

The following pipeline factors are hardcoded and cannot be configured:

| Factor | Value | Location | Impact |
|--------|-------|----------|--------|
| Context samples retained | 200ms | pipeline.py:514 | Affects continuity between segments |
| Minimum interim audio | 0.5s | pipeline.py:662 | Minimum meaningful interim |
| VAD check minimum | 8000 samples (0.5s) | pipeline.py:336 | Must have enough audio for VAD |
| Speech duration for interim | ≥ 1.0s | pipeline.py:375 | Won't send interim for very short speech |
