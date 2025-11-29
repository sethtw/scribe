# Performance Analysis Report

**Generated**: 2025-11-27T21:18:08.034378
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_quality_responsive (RTF: 0.257)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.371 | 97.8% | 366 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.381 | 97.9% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.287 | 97.3% | 400 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.257 | 97.4% | 400 | 0.58 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 0.9x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 9.1 | 413.0 | 0.0 | 0.2 |
| cpu_base_default | 8.9 | 421.4 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 9.3 | 347.3 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.7 | 296.4 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_quality_responsive
2. **CPU-only option**: cpu_base_quality_responsive (RTF: 0.257)
3. **Primary bottleneck**: ASR (97.8% of processing time)