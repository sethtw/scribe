# Performance Analysis Report

**Generated**: 2026-02-12T13:48:04.656612
**Audio File**: M:\repos\scribe\frontend\public\sample_speech_2min.mp3
**Audio Duration**: 120.0s

## Executive Summary

- **Fastest config**: cpu_small_default (RTF: 0.000)
- **Real-time capable**: 4 / 4 configurations

## Results Comparison

| Test | Device | Model | RTF | ASR % | Words | Confidence | Memory (MB) |
|------|--------|-------|-----|-------|-------|------------|-------------|
| cpu_small_default | cpu | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_base_default | cpu | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_small_quality_responsive | cpu | small | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |
| cpu_base_quality_responsive | cpu | base | ✅ 0.000 | 0.0% | 0 | 0.00 | 0.0 |

## Model Comparison (Small vs Base)

- **cpu/default**: Small 0.0x faster than Base
- **cpu/quality_responsive**: Small 0.0x faster than Base

## Stage Timing Breakdown

| Test | VAD (ms) | ASR (ms) | Diarization (ms) | Alignment (ms) |
|------|----------|----------|------------------|----------------|
| cpu_small_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_base_default | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_small_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |
| cpu_base_quality_responsive | 0.0 | 0.0 | 0.0 | 0.0 |

## Recommendations

1. **Best for real-time D&D sessions**: cpu_small_default
2. **CPU-only option**: cpu_small_default (RTF: 0.000)