# System Patterns

## Architecture
- **Frontend**: Vite + React + TypeScript
  - Web Audio API for dual-source audio mixing (mic + system audio)
  - WebSocket client for streaming to backend
  - Type-safe state management for transcript segments

- **Backend**: Python 3.10+ + FastAPI
  - Faster-Whisper (CTranslate2 with INT8 quantization) for ASR
  - Silero VAD for silence filtering
  - Diart for streaming speaker diarization
  - WebSocket server for real-time communication

## Development Workflow
1. **Plan-Execute-Verify Cycle**: Never write code without a plan in active_context.md
2. **Strict TDD**: Write failing test ’ Implement ’ Verify ’ Commit
3. **Type Safety**: Use TypeScript in frontend, dataclasses/TypedDict in Python backend
4. **Atomic Commits**: Small, focused commits with conventional commit messages

## Testing Strategy
- **Backend**: pytest for unit tests, coverage target: >80%
- **Frontend**: Vitest for components, Playwright for E2E (Phase 3+)
- **Performance**: RTF (Real-Time Factor) benchmarks required for all ASR changes

## File Organization
```
backend/
  src/
    types.py        # Central type definitions (dataclasses)
    config.py       # Model paths, device selection, hyperparameters
    vad.py          # Silero VAD wrapper
    asr.py          # Faster-Whisper wrapper
    diarization.py  # Diart streaming wrapper
    alignment.py    # Temporal alignment logic
    pipeline.py     # Orchestration layer
    cli.py          # Command-line interface
  tests/
    test_*.py       # Mirrors src/ structure
  requirements.txt
```

## Key Technical Constraints
- **Latency Target**: 2-4 seconds end-to-end (inherent to diarization window)
- **Hardware Target**: RTX 3060 (12GB VRAM) or graceful CPU fallback
- **Audio Format**: 16kHz mono, Opus-encoded WebM from frontend
- **Model Quantization**: INT8 for large-v2 (~3GB VRAM vs ~10GB FP16)

## Code Quality Standards
- **Python**: Ruff for linting/formatting, mypy for type checking
- **TypeScript**: ESLint with strict config
- **Commit Messages**: Conventional commits (feat:, fix:, chore:, test:)
- **Documentation**: Inline comments only for non-obvious logic; prefer self-documenting code

## Phase Boundaries
1. **Phase 1**: Backend inference engine (file-based input, JSON output)
2. **Phase 2**: Frontend audio capture (no backend connection)
3. **Phase 3**: WebSocket integration + live UI
4. **Phase 4**: Optimization (prompt engineering, hallucination guard, packaging)
