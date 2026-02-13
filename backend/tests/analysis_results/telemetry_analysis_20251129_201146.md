# Performance Analysis Report

**Generated**: 2025-11-29T20:11:46.246400
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_small_default (RTF: 0.532)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.594 | 98.9% | 426 | 0.66 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.636 | 98.3% | 557 | 0.64 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.573 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.636 | 98.5% | 557 | 0.64 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.532 | 98.6% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.627 | 98.5% | 557 | 0.64 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.609 | 98.6% | 426 | 0.66 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.667 | 98.5% | 557 | 0.64 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 0.9x faster than CPU
- **small/quality_responsive**: GPU 1.0x faster than CPU
- **base/default**: GPU 1.1x faster than CPU
- **base/quality_responsive**: GPU 1.0x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 1.1x faster than Base
- **cpu/quality_responsive**: Small 1.1x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 6.5 | 575.9 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 8.8 | 518.9 | 0.0 | 0.0 |
| cuda_base_default | 7.4 | 597.5 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 7.7 | 505.0 | 0.0 | 0.0 |
| cpu_small_default | 7.5 | 558.6 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 7.4 | 512.2 | 0.0 | 0.2 |
| cpu_base_default | 7.9 | 584.0 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.2 | 500.3 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_small_default
2. **CPU-only option**: cpu_small_default (RTF: 0.532)
3. **Primary bottleneck**: ASR (98.9% of processing time)