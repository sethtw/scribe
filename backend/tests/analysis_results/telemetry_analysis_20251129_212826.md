# Performance Analysis Report

**Generated**: 2025-11-29T21:28:26.402998
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_default (RTF: 0.570)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.583 | 98.8% | 426 | 0.66 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.570 | 99.0% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.655 | 98.6% | 557 | 0.64 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.649 | 98.6% | 557 | 0.64 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 7.1 | 611.2 | 0.0 | 0.2 |
| cpu_base_default | 6.4 | 625.1 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 6.9 | 515.3 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 7.3 | 538.1 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_default
2. **CPU-only option**: cpu_base_default (RTF: 0.570)
3. **Primary bottleneck**: ASR (98.8% of processing time)