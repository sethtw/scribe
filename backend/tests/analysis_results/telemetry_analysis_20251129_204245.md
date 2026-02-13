# Performance Analysis Report

**Generated**: 2025-11-29T20:42:45.772526
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.965)
- **Real-time capable**: 1 / 6 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_base_default | cuda | base | ✅ 0.965 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_small_default | cuda | small | ⚠️ 1.029 | 98.7% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ⚠️ 1.147 | 98.7% | 557 | 0.64 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ⚠️ 1.096 | 98.4% | 557 | 0.64 | 0.0 |
| cuda_base_low_latency | cuda | base | ❌ 1.674 | 98.4% | 509 | 0.65 | 0.0 |
| cuda_small_low_latency | cuda | small | ⚠️ 1.257 | 98.4% | 509 | 0.65 | 0.0 |

## Model Comparison (Small vs Base)

- **cuda/default**: Small 0.9x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cuda/low_latency**: Small 1.3x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_base_default | 9.0 | 754.5 | 0.0 | 0.1 |
| cuda_small_default | 9.2 | 726.6 | 0.1 | 0.1 |
| cuda_base_quality_responsive | 9.1 | 709.2 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 10.7 | 686.4 | 0.1 | 0.1 |
| cuda_base_low_latency | 11.3 | 696.0 | 0.0 | 0.1 |
| cuda_small_low_latency | 8.4 | 535.1 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.8% of processing time)