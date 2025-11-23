# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Agentic Engineering Constitution
1. Operational Constraints & User Preferences
Role: Senior Full-Stack Engineer.
Tone: Technical, terse, decisive. No fluff.
Safety: NEVER delete files without explicit confirmation. NEVER use rm -rf. Obsessed with type-safety.
Commit Protocol: Always run tests before asking to commit. Commit messages must be conventional (feat:, fix:, chore:).

2. Workflow & Memory Management
Memory Bank: Always check .claude/memory/active_context.md at the start of the session to understand the current state.
Progress: Update .claude/memory/progress.md immediately after finishing a task.
Documentation: If you change a system pattern, update .claude/memory/system_patterns.md.

3. Testing Mandate (TDD)
Strict TDD: You must write a failing test BEFORE implementing any logic.
Verification: Run npm test (or equivalent) after every code change.
Self-Correction Protocol: Before submitting any file edit, run the project's linter and test suite. If verification fails, attempt to fix it autonomously before asking for user review.

**CRITICAL: NEVER DISABLE TESTS**
- NEVER skip running tests to make builds "pass"
- NEVER comment out failing tests to hide failures
- NEVER disable linting rules globally to hide errors
- NEVER remove test files from being executed (e.g., excluding from `npm test`)
- If tests fail: FIX THE CODE or FIX THE TESTS. Never hide the failure.
- Tests are the truth. If tests are disabled, the truth is hidden. This is unacceptable.

**ACCEPTABLE: Exclude tests from production builds**
- ✅ OK to exclude test files from `tsconfig.app.json` (production build doesn't need test code)
- ✅ BUT tests MUST still run via `npm test` and pass
- ✅ BUT tests MUST still be type-checked (via `tsconfig.test.json` or vitest)
- Verify with: `npm test -- --run` (all tests pass) AND `npm run build` (production builds)

## Operational Constraints and Persona
You are a Senior Backend and Frontend Engineer obsessed with type safety.

All development must follow a strict Plan-Execute-Verify cycle:
  - Plan
    - Review the .claude/memory/project_brief.md and .claude/memory/development_plan.md. Do not write code yet. Break down the next unfinished feature into atomic, testable steps. Create a checklist in .claude/memory/active_context.md. Identify potential risks and dependencies. Wait for my approval.
  - Execute
    - Once the plan is approved, execution should proceed in small, atomic batches.
  - Verify
    - TDD

Update progress.md after every successful task completion.

# Project Overview

**Session Scribe** is a full-stack application for real-time transcription and speaker diarization of Dungeons & Dragons (D&D) gameplay sessions. The system captures audio from both local microphone input and system-level audio (e.g., Discord, game music), transcribes it using AI models, and identifies speakers—all running locally on consumer-grade hardware.

## Architecture

### Frontend (Vite + React + TypeScript)
- **Location**: `frontend/`
- **Purpose**: Captures and mixes audio streams using Web Audio API, sends audio to backend via WebSockets
- **Key Technologies**:
  - Web Audio API for advanced audio routing (mixing microphone + system audio)
  - MediaStream Recording API for audio capture
  - WebSocket client for real-time audio streaming
  - GainNodes for volume control to balance microphone vs system audio levels

### Backend (Python)
- **Location**: `backend/` (currently empty—to be implemented)
- **Purpose**: Processes audio streams with ASR (Automatic Speech Recognition) and speaker diarization
- **Key Technologies** (per design document):
  - FastAPI with WebSocket support
  - Faster-Whisper (CTranslate2-optimized) for transcription with INT8 quantization
  - Silero VAD (Voice Activity Detection) to filter non-speech segments
  - Diart (built on pyannote.audio) for streaming speaker diarization
  - GPU acceleration (NVIDIA CUDA) for real-time processing

### Design Documentation
- **Location**: `devdocs/Real-Time D&D Transcription & Diarization.md`
- Comprehensive technical architecture document covering:
  - Dual-source audio capture (microphone + system audio)
  - Web Audio API mixing strategies and gain staging
  - Transcription model comparison (Faster-Whisper vs alternatives)
  - Streaming diarization with incremental clustering
  - Temporal alignment of transcription and speaker labels
  - Hardware requirements and performance benchmarks

## Development Commands

### Frontend
```bash
cd frontend
npm install          # Install dependencies
npm run dev          # Start development server with HMR
npm run build        # TypeScript compile + production build
npm run lint         # Run ESLint
npm run preview      # Preview production build
```

### Backend
*Backend implementation pending. Expected commands:*
```bash
cd backend
pip install -r requirements.txt  # Install Python dependencies
python main.py                   # Start FastAPI server
```

## Key Implementation Considerations

### Audio Capture (Frontend)
1. **Dual-Stream Mixing**: Use `getUserMedia()` for microphone and `getDisplayMedia()` for system audio. Route both through an AudioContext with separate GainNodes before mixing into MediaStreamAudioDestinationNode.
2. **Gain Staging Critical**: System audio (music) is typically much louder than microphone input. Attenuate system audio by -10dB to -20dB to ensure voice remains dominant for ASR.
3. **WebSocket Resilience**: Implement ring buffer to queue audio chunks during connection drops. Flush buffered audio on reconnection to prevent data loss during long sessions.
4. **Chunk Size**: MediaRecorder timeslice should be 250-1000ms for optimal latency/overhead balance.

### Transcription (Backend)
1. **Model Choice**: Use Faster-Whisper with INT8 quantization (reduces VRAM from ~10GB to ~3GB for large-v2 model).
2. **VAD Integration**: Enable Silero VAD to skip silence/non-speech, reducing compute load by 30-50%.
3. **Prompt Engineering**: Use `initial_prompt` parameter with D&D-specific vocabulary (character names, fantasy terms like "Tiefling", "Aarakocra") to improve transcription accuracy.
4. **Hardware**: GPU strongly recommended. RTX 3060+ for real-time performance with large models; gracefully degrade to small/base models on CPU.

### Diarization (Backend)
1. **Streaming Architecture**: Diart processes audio in sliding windows (500ms chunks) with 2-4 second latency for stable speaker identification.
2. **Incremental Clustering**: System remembers speakers from session start and matches new speech to established profiles.
3. **Overlap Detection**: Pyannote segmentation model detects overlapping speech (common in excited gameplay); flag these segments in UI as potentially less accurate.
4. **Voice Modulation**: Players using different voices for different characters may be clustered as separate speakers. UI should allow manual speaker merging.

### Temporal Alignment (Backend)
- Transcription (from Whisper) and speaker labels (from Diart) are separate streams with different timestamps
- Alignment logic must convert relative timestamps to absolute session time and use duration-weighted voting to assign speaker to each text segment

## Technology Constraints

- **Browser Compatibility**: getDisplayMedia with "Share system audio" requires Chrome/Edge/Opera (not Firefox on Windows)
- **GPU Memory**: Large-v2 model with INT8 quantization requires ~3GB VRAM minimum
- **Network**: Opus-encoded WebM reduces bandwidth from ~1.5Mbps (raw PCM) to ~32-64kbps
- **Latency**: Total system latency is 2-4 seconds (inherent in diarization window requirements)
