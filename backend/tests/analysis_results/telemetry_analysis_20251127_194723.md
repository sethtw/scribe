# Performance Analysis Report

**Generated**: 2025-11-27T19:47:23.937209
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_quality_responsive (RTF: 0.338)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.353 | 98.1% | 366 | 0.58 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.350 | 98.2% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.341 | 97.4% | 400 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.338 | 97.6% | 400 | 0.58 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.500 | 97.6% | 433 | 0.56 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.494 | 97.3% | 433 | 0.56 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 8.4 | 429.1 | 0.0 | 0.0 |
| cuda_small_default | 7.8 | 429.8 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 10.5 | 392.7 | 0.0 | 0.1 |
| cuda_small_quality_responsive | 9.5 | 383.1 | 0.0 | 0.1 |
| cuda_base_low_latency | 8.6 | 354.2 | 0.0 | 0.0 |
| cuda_small_low_latency | 9.7 | 346.1 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_quality_responsive
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.1% of processing time)