# Performance Analysis Report

**Generated**: 2025-11-27T19:50:41.709868
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_quality_responsive (RTF: 0.349)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.405 | 98.1% | 366 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.395 | 98.0% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.354 | 97.7% | 400 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.349 | 98.1% | 400 | 0.58 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 8.7 | 449.5 | 0.0 | 0.2 |
| cpu_base_default | 8.9 | 448.9 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 9.7 | 412.1 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.6 | 413.6 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_quality_responsive
2. **CPU-only option**: cpu_base_quality_responsive (RTF: 0.349)
3. **Primary bottleneck**: ASR (98.1% of processing time)