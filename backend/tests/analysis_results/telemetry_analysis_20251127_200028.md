# Performance Analysis Report

**Generated**: 2025-11-27T20:00:28.153169
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_quality_responsive (RTF: 0.488)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.556 | 97.5% | 366 | 0.58 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.540 | 97.8% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.488 | 97.6% | 400 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.492 | 97.6% | 400 | 0.58 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.701 | 98.0% | 433 | 0.56 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.718 | 98.1% | 433 | 0.56 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 11.2 | 447.7 | 0.0 | 0.1 |
| cuda_small_default | 10.4 | 476.0 | 0.3 | 0.0 |
| cuda_base_quality_responsive | 10.2 | 413.6 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 10.4 | 433.4 | 0.0 | 0.0 |
| cuda_base_low_latency | 9.6 | 483.1 | 0.0 | 0.1 |
| cuda_small_low_latency | 9.9 | 505.6 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_quality_responsive
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (97.5% of processing time)