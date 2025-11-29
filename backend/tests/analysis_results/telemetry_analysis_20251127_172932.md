# Performance Analysis Report

**Generated**: 2025-11-27T17:29:32.861856
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_default (RTF: 0.356)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.401 | 98.7% | 378 | 0.55 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.422 | 98.6% | 419 | 0.55 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.356 | 98.5% | 378 | 0.55 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.415 | 98.5% | 419 | 0.55 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.379 | 98.3% | 378 | 0.55 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.416 | 98.5% | 419 | 0.55 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.373 | 98.4% | 378 | 0.55 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.416 | 98.4% | 419 | 0.55 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 0.9x faster than CPU
- **small/quality_responsive**: GPU 1.0x faster than CPU
- **base/default**: GPU 1.0x faster than CPU
- **base/quality_responsive**: GPU 1.0x faster than CPU

## Model Comparison (Small vs Base)

- **cuda/default**: Small 0.9x faster than Base
- **cuda/quality_responsive**: Small 1.0x faster than Base
- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cuda_small_default | 7.4 | 585.3 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 7.6 | 537.2 | 0.0 | 0.0 |
| cuda_base_default | 7.5 | 497.7 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 8.1 | 540.5 | 0.0 | 0.0 |
| cpu_small_default | 9.1 | 552.9 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 8.1 | 529.9 | 0.0 | 0.2 |
| cpu_base_default | 8.3 | 527.2 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 8.4 | 538.0 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_default
2. **CPU-only option**: cpu_base_default (RTF: 0.373)
3. **Primary bottleneck**: ASR (98.7% of processing time)