# Performance Analysis Report

**Generated**: 2025-11-28T00:15:09.102842
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_small_default (RTF: 0.962)
- **Real-time capable**: 3 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.969 | 99.0% | 426 | 0.66 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ⚠️ 1.121 | 98.7% | 557 | 0.64 | 0.0 |
| cuda_base_default | cuda | base | ⚠️ 1.009 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ⚠️ 1.072 | 98.9% | 557 | 0.64 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.962 | 98.7% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ⚠️ 1.086 | 98.8% | 557 | 0.64 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.993 | 98.9% | 426 | 0.66 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ⚠️ 1.096 | 98.6% | 557 | 0.64 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.0x faster than CPU
- **small/quality_responsive**: GPU 1.0x faster than CPU
- **base/default**: GPU 1.0x faster than CPU
- **base/quality_responsive**: GPU 1.0x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 7.7 | 780.1 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 9.0 | 706.8 | 0.0 | 0.0 |
| cuda_base_default | 8.7 | 723.7 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 7.8 | 731.7 | 0.0 | 0.1 |
| cpu_small_default | 9.1 | 705.5 | 0.0 | 0.3 |
| cpu_small_quality_responsive | 8.6 | 737.2 | 0.0 | 0.2 |
| cpu_base_default | 7.8 | 726.0 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 10.0 | 722.8 | 0.0 | 0.3 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_small_default
2. **CPU-only option**: cpu_small_default (RTF: 0.962)
3. **Primary bottleneck**: ASR (99.0% of processing time)