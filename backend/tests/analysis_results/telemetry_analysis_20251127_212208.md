# Performance Analysis Report

**Generated**: 2025-11-27T21:22:08.945366
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cuda_base_quality_responsive (RTF: 0.217)
- **Real-time capable**: 8 / 8 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cuda_small_default | cuda | small | ✅ 0.246 | 97.5% | 366 | 0.58 | 0.0 |
| cuda_small_quality_responsive | cuda | small | ✅ 0.221 | 97.2% | 400 | 0.58 | 0.0 |
| cuda_base_default | cuda | base | ✅ 0.237 | 97.7% | 366 | 0.58 | 0.0 |
| cuda_base_quality_responsive | cuda | base | ✅ 0.217 | 97.2% | 400 | 0.58 | 0.0 |
| cpu_small_default | cpu | small | ✅ 0.232 | 97.6% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.222 | 97.2% | 400 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.237 | 97.6% | 366 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.224 | 97.1% | 400 | 0.58 | 0.0 |

## Hardware Comparison (GPU vs CPU)

- **small/default**: GPU 0.9x faster than CPU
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
| cuda_small_default | 8.1 | 311.7 | 0.0 | 0.0 |
| cuda_small_quality_responsive | 7.1 | 251.1 | 0.0 | 0.0 |
| cuda_base_default | 7.0 | 302.1 | 0.0 | 0.0 |
| cuda_base_quality_responsive | 7.0 | 246.5 | 0.0 | 0.0 |
| cpu_small_default | 7.1 | 294.4 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 7.1 | 252.1 | 0.0 | 0.1 |
| cpu_base_default | 7.4 | 301.2 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.3 | 253.9 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cuda_base_quality_responsive
2. **CPU-only option**: cpu_small_quality_responsive (RTF: 0.222)
3. **Primary bottleneck**: ASR (97.5% of processing time)