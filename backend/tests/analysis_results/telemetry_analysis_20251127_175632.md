# Performance Analysis Report

**Generated**: 2025-11-27T17:56:32.429024
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.000)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 0.0x faster than Base
- **cuda/quality_responsive**: Small 0.0x faster than Base
- **cuda/low_latency**: Small 0.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_small_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_base_low_latency | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_small_low_latency | 0.0 | 0.0 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)