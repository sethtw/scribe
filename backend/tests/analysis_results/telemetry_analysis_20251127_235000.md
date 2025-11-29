# Performance Analysis Report

**Generated**: 2025-11-27T23:50:00.977016
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.539)
- **Real-time capable**: 6 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.539 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.542 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.588 | 98.5% | 557 | 0.64 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.639 | 98.6% | 557 | 0.64 | 0.0 |
| cuda_base_low_latency | cuda | base | ✅ 0.712 | 98.6% | 509 | 0.65 | 0.0 |
| cuda_small_low_latency | cuda | small | ✅ 0.954 | 98.6% | 509 | 0.65 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 0.9x faster than Base
- **cuda/low_latency**: Small 0.7x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 7.5 | 596.3 | 0.0 | 0.0 |
| cuda_small_default | 7.0 | 598.5 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 7.5 | 514.3 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 7.1 | 507.5 | 0.0 | 0.0 |
| cuda_base_low_latency | 7.1 | 484.5 | 0.0 | 0.0 |
| cuda_small_low_latency | 8.5 | 612.2 | 0.0 | 0.1 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.8% of processing time)