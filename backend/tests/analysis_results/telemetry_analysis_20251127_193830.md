# Performance Analysis Report

**Generated**: 2025-11-27T19:38:30.323595
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_quality_responsive (RTF: 0.230)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.247 | 97.7% | 366 | 0.58 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.250 | 97.5% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.232 | 97.1% | 400 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.230 | 97.2% | 400 | 0.58 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.330 | 97.4% | 433 | 0.56 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.326 | 97.4% | 433 | 0.56 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 7.3 | 315.3 | 0.0 | 0.0 |
| cuda_small_default | 8.2 | 316.2 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 7.8 | 263.5 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 7.3 | 261.3 | 0.0 | 0.0 |
| cuda_base_low_latency | 7.2 | 273.1 | 0.0 | 0.0 |
| cuda_small_low_latency | 7.2 | 270.0 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_quality_responsive
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (97.7% of processing time)