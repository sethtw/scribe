# Performance Analysis Report

**Generated**: 2025-11-27T20:40:27.479229
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_quality_responsive (RTF: 0.479)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.655 | 98.0% | 366 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.608 | 98.3% | 400 | 0.58 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.716 | 97.8% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.677 | 97.9% | 400 | 0.58 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.737 | 97.7% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.549 | 97.6% | 400 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.535 | 97.3% | 366 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.479 | 97.5% | 400 | 0.58 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.1x faster than CPU
- **small/quality_responsive**: GPU 0.9x faster than CPU
- **base/default**: GPU 0.7x faster than CPU
- **base/quality_responsive**: GPU 0.7x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.1x faster than Base
- **cuda/quality_responsive**: Small 1.1x faster than Base
- **cpu/default**: Small 0.7x faster than Base
- **cpu/quality_responsive**: Small 0.9x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 10.5 | 508.8 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 9.9 | 573.7 | 0.0 | 0.0 |
| cuda_base_default | 14.8 | 654.3 | 0.2 | 0.0 |
| cuda_base_quality_responsive | 14.0 | 646.9 | 0.0 | 0.0 |
| cpu_small_default | 14.4 | 619.8 | 0.0 | 0.3 |
| cpu_small_quality_responsive | 10.4 | 429.8 | 0.0 | 0.2 |
| cpu_base_default | 12.3 | 453.7 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 10.7 | 429.3 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_quality_responsive
2. **CPU-only option**: cpu_base_quality_responsive (RTF: 0.479)
3. **Primary bottleneck**: ASR (98.0% of processing time)