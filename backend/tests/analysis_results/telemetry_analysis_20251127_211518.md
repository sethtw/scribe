# Performance Analysis Report

**Generated**: 2025-11-27T21:15:18.666282
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_quality_responsive (RTF: 0.339)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.368 | 98.0% | 366 | 0.58 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.369 | 97.8% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.349 | 97.8% | 400 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.339 | 97.8% | 400 | 0.58 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.485 | 97.6% | 433 | 0.56 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.484 | 97.4% | 433 | 0.56 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 8.8 | 426.2 | 0.0 | 0.0 |
| cuda_small_default | 9.1 | 415.8 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 9.0 | 405.6 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 9.1 | 399.5 | 0.0 | 0.0 |
| cuda_base_low_latency | 8.8 | 362.0 | 0.0 | 0.0 |
| cuda_small_low_latency | 9.4 | 357.3 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_quality_responsive
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.0% of processing time)