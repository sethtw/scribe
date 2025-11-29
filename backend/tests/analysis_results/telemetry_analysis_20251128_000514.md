# Performance Analysis Report

**Generated**: 2025-11-28T00:05:14.601235
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.950)
- **Real-time capable**: 2 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.950 | 98.9% | 426 | 0.66 | 0.0 |
| cuda_small_default | cuda | small | ✅ 0.958 | 98.7% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ⚠️ 1.116 | 98.8% | 557 | 0.64 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ⚠️ 1.120 | 98.9% | 557 | 0.64 | 0.0 |
| cuda_base_low_latency | cuda | base | ⚠️ 1.389 | 98.6% | 509 | 0.65 | 0.0 |
| cuda_small_low_latency | cuda | small | ⚠️ 1.385 | 98.5% | 509 | 0.65 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 8.0 | 757.9 | 0.0 | 0.1 |
| cuda_small_default | 9.0 | 681.8 | 0.0 | 0.1 |
| cuda_base_quality_responsive | 8.9 | 709.4 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 7.7 | 729.7 | 0.0 | 0.0 |
| cuda_base_low_latency | 8.9 | 626.4 | 0.1 | 0.1 |
| cuda_small_low_latency | 9.6 | 631.1 | 0.1 | 0.1 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.9% of processing time)