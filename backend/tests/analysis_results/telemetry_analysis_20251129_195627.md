# Performance Analysis Report

**Generated**: 2025-11-29T19:56:27.975883
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.550)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.550 | 98.7% | 426 | 0.66 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.560 | 98.7% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.626 | 98.4% | 557 | 0.64 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.597 | 98.7% | 557 | 0.64 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.741 | 98.5% | 509 | 0.65 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.720 | 98.5% | 509 | 0.65 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 7.4 | 570.5 | 0.0 | 0.0 |
| cuda_small_default | 7.4 | 571.0 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 8.0 | 510.5 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 6.5 | 500.8 | 0.0 | 0.0 |
| cuda_base_low_latency | 7.6 | 501.6 | 0.0 | 0.0 |
| cuda_small_low_latency | 7.1 | 483.4 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.7% of processing time)