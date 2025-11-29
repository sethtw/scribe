# Performance Analysis Report

**Generated**: 2025-11-27T19:59:09.197038
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_default (RTF: 0.423)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.423 | 96.9% | 366 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.487 | 97.7% | 400 | 0.58 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.530 | 97.9% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.476 | 97.9% | 400 | 0.58 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.549 | 97.7% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.488 | 97.8% | 400 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.520 | 98.1% | 366 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.462 | 97.5% | 400 | 0.58 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.3x faster than CPU
- **small/quality_responsive**: GPU 1.0x faster than CPU
- **base/default**: GPU 1.0x faster than CPU
- **base/quality_responsive**: GPU 1.0x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.3x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 0.9x faster than Base
- **cpu/quality_responsive**: Small 0.9x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 13.1 | 405.6 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 10.6 | 449.2 | 0.1 | 0.1 |
| cuda_base_default | 9.8 | 462.4 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 9.4 | 440.8 | 0.0 | 0.0 |
| cpu_small_default | 10.4 | 463.6 | 0.0 | 0.3 |
| cpu_small_quality_responsive | 10.0 | 449.8 | 0.0 | 0.2 |
| cpu_base_default | 9.7 | 524.0 | 0.0 | 0.3 |
| cpu_base_quality_responsive | 10.2 | 402.2 | 0.0 | 0.3 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_default
2. **CPU-only option**: cpu_base_quality_responsive (RTF: 0.462)
3. **Primary bottleneck**: ASR (96.9% of processing time)