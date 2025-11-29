# Performance Analysis Report

**Generated**: 2025-11-27T20:04:56.784290
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_small_quality_responsive (RTF: 0.476)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.549 | 98.0% | 366 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.551 | 97.8% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.476 | 97.6% | 400 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.501 | 97.7% | 400 | 0.58 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.1x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 8.7 | 446.4 | 0.0 | 0.3 |
| cpu_base_default | 9.6 | 442.0 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 10.2 | 424.0 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 10.4 | 452.2 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_small_quality_responsive
2. **CPU-only option**: cpu_small_quality_responsive (RTF: 0.476)
3. **Primary bottleneck**: ASR (98.0% of processing time)