# Performance Analysis Report

**Generated**: 2025-11-29T21:38:15.122971
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.538)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.539 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.595 | 98.7% | 557 | 0.64 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.538 | 98.8% | 426 | 0.66 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.615 | 98.6% | 557 | 0.64 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.542 | 98.8% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.605 | 98.6% | 557 | 0.64 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.546 | 98.7% | 426 | 0.66 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.722 | 97.4% | 557 | 0.64 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 1.0x faster than CPU
- **small/quality_responsive**: GPU 1.0x faster than CPU
- **base/default**: GPU 1.0x faster than CPU
- **base/quality_responsive**: GPU 1.2x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 1.0x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.2x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 6.7 | 565.8 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 6.8 | 508.5 | 0.0 | 0.0 |
| cuda_base_default | 6.8 | 570.3 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 6.9 | 497.5 | 0.0 | 0.0 |
| cpu_small_default | 7.4 | 596.6 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 7.1 | 510.4 | 0.0 | 0.2 |
| cpu_base_default | 7.1 | 574.8 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 15.4 | 586.2 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only option**: cpu_small_default (RTF: 0.542)
3. **Primary bottleneck**: ASR (98.8% of processing time)