# Performance Analysis Report

**Generated**: 2025-11-27T20:14:02.937336
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_quality_responsive (RTF: 0.464)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.547 | 97.9% | 366 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.464 | 97.7% | 400 | 0.58 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.526 | 98.3% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.479 | 97.4% | 400 | 0.58 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.527 | 98.0% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.493 | 97.1% | 400 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.620 | 98.1% | 366 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.597 | 97.9% | 400 | 0.58 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.0x faster than CPU
- **small/quality_responsive**: GPU 1.1x faster than CPU
- **base/default**: GPU 1.2x faster than CPU
- **base/quality_responsive**: GPU 1.2x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 1.2x faster than Base
- **cpu/quality_responsive**: Small 1.2x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 9.3 | 438.8 | 0.0 | 0.1 |
| cuda_small_quality_responsive | 10.0 | 425.1 | 0.0 | 0.0 |
| cuda_base_default | 8.9 | 504.7 | 0.0 | 0.1 |
| cuda_base_quality_responsive | 11.2 | 426.2 | 0.0 | 0.0 |
| cpu_small_default | 10.4 | 518.5 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 13.0 | 439.7 | 0.0 | 0.2 |
| cpu_base_default | 10.9 | 562.8 | 0.0 | 0.3 |
| cpu_base_quality_responsive | 11.9 | 555.5 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_quality_responsive
2. **CPU-only option**: cpu_small_quality_responsive (RTF: 0.493)
3. **Primary bottleneck**: ASR (97.9% of processing time)