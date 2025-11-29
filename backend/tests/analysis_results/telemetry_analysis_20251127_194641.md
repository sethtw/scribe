# Performance Analysis Report

**Generated**: 2025-11-27T19:46:41.785226
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_default (RTF: 0.305)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.305 | 97.1% | 366 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.321 | 97.9% | 400 | 0.58 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.343 | 98.0% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.323 | 97.8% | 400 | 0.58 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.366 | 97.8% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.343 | 97.9% | 400 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.380 | 98.1% | 366 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.345 | 97.8% | 400 | 0.58 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.2x faster than CPU
- **small/quality_responsive**: GPU 1.1x faster than CPU
- **base/default**: GPU 1.1x faster than CPU
- **base/quality_responsive**: GPU 1.1x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.1x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 12.0 | 408.7 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 8.3 | 385.5 | 0.0 | 0.0 |
| cuda_base_default | 8.2 | 404.1 | 0.0 | 0.1 |
| cuda_base_quality_responsive | 8.7 | 395.6 | 0.0 | 0.1 |
| cpu_small_default | 9.5 | 427.0 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 8.6 | 414.0 | 0.0 | 0.2 |
| cpu_base_default | 8.4 | 438.0 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 8.7 | 400.4 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_default
2. **CPU-only option**: cpu_small_quality_responsive (RTF: 0.343)
3. **Primary bottleneck**: ASR (97.1% of processing time)