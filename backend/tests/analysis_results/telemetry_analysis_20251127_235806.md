# Performance Analysis Report

**Generated**: 2025-11-27T23:58:06.075292
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_small_default (RTF: 0.892)
- **Real-time capable**: 2 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.892 | 98.7% | 426 | 0.66 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.910 | 98.8% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ⚠️ 1.033 | 98.3% | 557 | 0.64 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ⚠️ 1.068 | 98.7% | 557 | 0.64 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 9.4 | 757.4 | 0.0 | 0.3 |
| cpu_base_default | 9.2 | 773.3 | 0.0 | 0.3 |
| cpu_small_quality_responsive | 11.9 | 720.0 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 9.4 | 734.9 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_small_default
2. **CPU-only option**: cpu_small_default (RTF: 0.892)
3. **Primary bottleneck**: ASR (98.7% of processing time)