# Performance Analysis Report

**Generated**: 2025-11-29T21:23:17.752649
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.585)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.585 | 98.6% | 426 | 0.66 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.593 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.693 | 98.6% | 557 | 0.64 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.641 | 98.6% | 557 | 0.64 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.774 | 98.5% | 509 | 0.65 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.760 | 98.5% | 509 | 0.65 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.1x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 8.9 | 646.1 | 0.0 | 0.0 |
| cuda_small_default | 7.4 | 608.6 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 6.6 | 478.8 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 7.5 | 533.3 | 0.0 | 0.0 |
| cuda_base_low_latency | 7.4 | 501.9 | 0.0 | 0.0 |
| cuda_small_low_latency | 7.1 | 479.6 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.6% of processing time)