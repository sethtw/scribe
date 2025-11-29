# Performance Analysis Report

**Generated**: 2025-11-28T00:14:09.274982
**Audio File**: /app/test_audio/sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_base_default (RTF: 1.012)
- **Real-time capable**: 0 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ⚠️ 1.018 | 98.7% | 426 | 0.66 | 0.0 |
| cpu_base_default | cpu | base | ⚠️ 1.012 | 98.9% | 426 | 0.66 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ⚠️ 1.150 | 98.9% | 557 | 0.64 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ⚠️ 1.162 | 98.7% | 557 | 0.64 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 1.0x faster than Base
- **cpu/quality_responsive**: Small 1.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 9.0 | 724.5 | 0.0 | 0.4 |
| cpu_base_default | 7.6 | 721.0 | 0.0 | 0.2 |
| cpu_small_quality_responsive | 8.1 | 745.7 | 0.0 | 0.2 |
| cpu_base_quality_responsive | 9.3 | 732.6 | 0.0 | 0.2 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_base_default
2. **CPU-only**: Not viable for real-time (all configs RTF > 1.0)
3. **Primary bottleneck**: ASR (98.7% of processing time)