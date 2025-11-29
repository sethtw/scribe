# Performance Analysis Report

**Generated**: 2025-11-27T20:23:53.592473
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_quality_responsive (RTF: 0.637)
- **Real-time capable**: 4 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.681 | 98.3% | 366 | 0.58 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.730 | 98.3% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.637 | 98.3% | 400 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.652 | 98.2% | 400 | 0.58 | 0.0 |
| cuda_base_low_latency | cuda | base | ⚠️ 1.059 | 98.7% | 433 | 0.56 | 0.0 |
| cuda_small_low_latency | cuda | small | ⚠️ 1.209 | 98.5% | 433 | 0.56 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 0.9x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 0.9x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 10.5 | 601.8 | 0.0 | 0.0 |
| cuda_small_default | 10.4 | 592.5 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 10.1 | 588.4 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 11.2 | 613.5 | 0.0 | 0.0 |
| cuda_base_low_latency | 12.6 | 970.3 | 0.0 | 0.0 |
| cuda_small_low_latency | 10.9 | 757.4 | 0.2 | 0.1 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_quality_responsive
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.3% of processing time)