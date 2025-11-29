# Performance Analysis Report

**Generated**: 2025-11-27T20:29:59.803621
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_quality_responsive (RTF: 0.619)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.706 | 97.9% | 366 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.838 | 98.0% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.624 | 98.1% | 400 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.619 | 98.1% | 400 | 0.58 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.2x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 12.3 | 589.5 | 0.0 | 0.2 |
| cpu_base_default | 12.9 | 650.3 | 0.0 | 0.3 |
| cpu_small_quality_responsive | 11.0 | 583.1 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 10.6 | 564.1 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_quality_responsive
2. **CPU-only option**: cpu_base_quality_responsive (RTF: 0.619)
3. **Primary bottleneck**: ASR (97.9% of processing time)