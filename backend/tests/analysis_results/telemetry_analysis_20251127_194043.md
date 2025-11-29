# Performance Analysis Report

**Generated**: 2025-11-27T19:40:43.282619
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_small_quality_responsive (RTF: 0.235)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.253 | 97.8% | 366 | 0.58 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.253 | 97.6% | 366 | 0.58 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.235 | 97.0% | 400 | 0.58 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.239 | 97.1% | 400 | 0.58 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 7.0 | 322.8 | 0.0 | 0.2 |
| cpu_base_default | 7.6 | 323.7 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 7.9 | 265.9 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.9 | 271.2 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_small_quality_responsive
2. **CPU-only option**: cpu_small_quality_responsive (RTF: 0.235)
3. **Primary bottleneck**: ASR (97.8% of processing time)