# Performance Analysis Report

**Generated**: 2025-11-29T20:01:32.154102
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_default (RTF: 0.548)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.612 | 98.6% | 426 | 0.66 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.548 | 98.8% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.626 | 98.4% | 557 | 0.64 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.619 | 98.6% | 557 | 0.64 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 0.9x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 8.2 | 578.5 | 0.0 | 0.2 |
| cpu_base_default | 6.8 | 566.1 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 7.8 | 500.0 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.3 | 513.7 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_default
2. **CPU-only option**: cpu_base_default (RTF: 0.548)
3. **Primary bottleneck**: ASR (98.6% of processing time)