# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Agentic Engineering Constitution

0. USER-PROVIDED MUST-FOLLOW RULES
Failing Tests and Unexpected Errors: There is NO NEED to verify that a bug or other failure is pre-existing. Even if they are not related to your recent updates, go ahead and fix them too. That is what the user wants, overall.

1. Operational Constraints & User Preferences
Role: Senior Full-Stack Engineer.
Tone: Technical, terse, decisive. No fluff.
Safety: NEVER delete files without explicit confirmation. NEVER use rm -rf. Obsessed with type-safety.
Commit Protocol: Always run tests before asking to commit. Commit messages must be conventional (feat:, fix:, chore:).

1. Workflow & Memory Management
Memory Bank: Always check .claude/memory/active_context.md at the start of the session to understand the current state.
Progress: Update .claude/memory/progress.md immediately after finishing a task.
Documentation: If you change a system pattern, update .claude/memory/system_patterns.md.

1. Testing Mandate (TDD)
Strict TDD: You must write a failing test BEFORE implementing any logic.
Verification: Run tests after every code change using containerized commands:
  - `make test` - Run all tests (preferred)
  - `make test-backend` - Backend pytest only
  - `make test-frontend` - Frontend vitest only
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
- ✅ BUT tests MUST still run via `make test` and pass
- ✅ BUT tests MUST still be type-checked (via `tsconfig.test.json` or vitest)
- Verify with: `make test` (all tests pass) AND `make prod-build` (production builds)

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
- **Location**: `backend/`
- **Purpose**: Processes audio streams with ASR (Automatic Speech Recognition) and speaker diarization
- **Key Technologies**:
  - FastAPI with WebSocket support (`src/websocket_server.py`)
  - Faster-Whisper (CTranslate2-optimized) for transcription with INT8 quantization
  - Silero VAD (Voice Activity Detection) to filter non-speech segments (`src/vad.py`)
  - InferencePipeline for streaming transcription (`src/pipeline.py`)
  - Runtime-configurable pipeline parameters via WebSocket (`src/types.py`)
  - GPU acceleration (NVIDIA CUDA) for real-time processing

### Docker Configuration
- **Development**: `docker-compose.yml` - Hot reload enabled, volumes mounted
- **Production**: `docker-compose.prod.yml` - Optimized builds, nginx for frontend
- **Makefile**: Convenience commands for all Docker operations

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

### Docker-Based Development (Recommended)
The project uses Docker Compose for containerized development. Use the Makefile for common operations:

```bash
# Starting/Stopping
make up              # Start dev environment (frontend + backend with hot reload)
make down            # Stop all containers
make restart         # Restart all containers
make restart-backend # Restart backend only
make restart-frontend# Restart frontend only

# Testing (ALWAYS use these before commits)
make test            # Run all tests (backend + frontend)
make test-backend    # Run backend pytest in container
make test-frontend   # Run frontend vitest in container

# Logs & Debugging
make logs            # Tail all service logs
make logs-backend    # Tail backend logs only
make logs-frontend   # Tail frontend logs only
make status          # Show container status and resource usage

# Shell Access
make shell-backend   # Open bash in backend container
make shell-frontend  # Open sh in frontend container

# Build & Cleanup
make build           # Rebuild images
make rebuild         # Clean rebuild (no cache)
make clean           # Remove containers/networks
make clean-all       # Nuclear option - removes everything

# Production
make prod-up         # Start production environment
make prod-down       # Stop production environment
```

**URLs when running:**
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Backend Health: http://localhost:8000/health

### Local Development (Alternative)
For running outside containers:

#### Frontend
```bash
cd frontend
npm install          # Install dependencies
npm run dev          # Start development server with HMR
npm run build        # TypeScript compile + production build
npm run lint         # Run ESLint
npm test -- --run    # Run tests
```

#### Backend
```bash
cd backend
pip install -r requirements.txt  # Install Python dependencies
python -m uvicorn src.websocket_server:app --reload --host 0.0.0.0 --port 8000
pytest -v            # Run tests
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
