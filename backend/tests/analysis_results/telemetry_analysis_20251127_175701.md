# Performance Analysis Report

**Generated**: 2025-11-27T17:57:01.972464
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_small_default (RTF: 0.000)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 0.0x faster than CPU
- **small/quality_responsive**: GPU 0.0x faster than CPU
- **base/default**: GPU 0.0x faster than CPU
- **base/quality_responsive**: GPU 0.0x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 0.0x faster than Base
- **cuda/quality_responsive**: Small 0.0x faster than Base
- **cpu/default**: Small 0.0x faster than Base
- **cpu/quality_responsive**: Small 0.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_base_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_small_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_small_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_base_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_base_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_small_default
2. **CPU-only option**: cpu_small_default (RTF: 0.000)