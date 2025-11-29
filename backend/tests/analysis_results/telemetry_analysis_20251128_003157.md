# Performance Analysis Report

**Generated**: 2025-11-28T00:31:57.264396
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_default (RTF: 0.893)
- **Real-time capable**: 1 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.893 | 98.7% | 426 | 0.66 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ⚠️ 1.054 | 98.8% | 557 | 0.64 | 0.0 |
| cuda_base_default | cuda | base | ⚠️ 1.060 | 98.6% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ⚠️ 1.163 | 98.4% | 557 | 0.64 | 0.0 |
| cpu_small_default | cpu | small | ⚠️ 1.056 | 98.8% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ⚠️ 1.182 | 98.8% | 557 | 0.64 | 0.0 |
| cpu_base_default | cpu | base | ⚠️ 1.056 | 98.6% | 426 | 0.66 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ⚠️ 1.228 | 98.5% | 557 | 0.64 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.2x faster than CPU
- **small/quality_responsive**: GPU 1.1x faster than CPU
- **base/default**: GPU 1.0x faster than CPU
- **base/quality_responsive**: GPU 1.1x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.2x faster than Base
- **cuda/quality_responsive**: Small 1.1x faster than Base
- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 9.0 | 667.9 | 0.0 | 0.1 |
| cuda_small_quality_responsive | 8.5 | 712.0 | 0.0 | 0.1 |
| cuda_base_default | 9.8 | 714.7 | 0.0 | 0.1 |
| cuda_base_quality_responsive | 11.6 | 752.3 | 0.1 | 0.2 |
| cpu_small_default | 8.6 | 737.9 | 0.0 | 0.3 |
| cpu_small_quality_responsive | 8.4 | 725.7 | 0.0 | 0.2 |
| cpu_base_default | 9.6 | 698.3 | 0.0 | 0.4 |
| cpu_base_quality_responsive | 10.2 | 696.3 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.7% of processing time)