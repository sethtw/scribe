# Session Scribe

**Real-time transcription and speaker diarization for Dungeons & Dragons gameplay sessions.**

Session Scribe is a full-stack application that captures, transcribes, and identifies speakers in D&D sessions—all running locally on consumer hardware with GPU acceleration.

---

## Features

- **Real-time Transcription**: 2-4 second latency using Faster-Whisper (optimized Whisper with CTranslate2)
- **Speaker Diarization**: Automatic speaker identification and tracking across sessions
- **Dual-Source Audio**: Capture both microphone and system audio (Discord, game music) simultaneously
- **Privacy-First**: 100% local processing, no cloud APIs
- **GPU Accelerated**: CUDA support for RTX 3060+ (CPU fallback available)
- **D&D Optimized**: Custom prompts for fantasy vocabulary (character names, spells, locations)
- **Hot Reloading**: Docker development environment with HMR for fast iteration

---

## Quick Start (Docker - Recommended)

**Prerequisites:**
- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Make (or Git Bash on Windows)
- NVIDIA GPU with CUDA support (optional, for GPU acceleration)

**Start development environment:**
```bash
git clone <repository-url> scribe
cd scribe
make up
```

**Access:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000

**View logs:**
```bash
make logs
```

**Stop:**
```bash
make down
```

For detailed Docker instructions, GPU setup, and troubleshooting, see **[DOCKER.md](DOCKER.md)**.

---

## Architecture

### Tech Stack

**Frontend:**
- Vite + React 19 + TypeScript
- Web Audio API (dual-source mixing with gain control)
- WebSocket client with automatic reconnection
- Zustand for state management

**Backend:**
- Python 3.11 + FastAPI + WebSockets
- Faster-Whisper (CTranslate2 with INT8 quantization)
- Silero VAD (voice activity detection)
- Diart (streaming speaker diarization)
- PyTorch with CUDA support

### System Flow

```
┌──────────────────┐
│   User Browser   │
│  (Microphone +   │
│   System Audio)  │
└────────┬─────────┘
         │ Web Audio API (mixing)
         ▼
┌──────────────────┐
│  Frontend (Vite) │
│  - Opus encoding │
│  - WebSocket     │
└────────┬─────────┘
         │ ws://backend:8000/ws
         ▼
┌──────────────────────────────────┐
│  Backend (FastAPI)                │
│  ┌─────────────────────────────┐ │
│  │  Audio Queue                │ │
│  └────────┬────────────────────┘ │
│           ▼                       │
│  ┌─────────────────────────────┐ │
│  │  ML Pipeline                │ │
│  │  - Silero VAD (filter)      │ │
│  │  - Faster-Whisper (ASR)     │ │
│  │  - Diart (diarization)      │ │
│  │  - Temporal alignment       │ │
│  └────────┬────────────────────┘ │
│           ▼                       │
│  ┌─────────────────────────────┐ │
│  │  TranscriptSegment          │ │
│  │  {text, speaker, time}      │ │
│  └────────┬────────────────────┘ │
└───────────┼──────────────────────┘
            │ WebSocket broadcast
            ▼
   ┌─────────────────┐
   │  Frontend UI    │
   │  - Live log     │
   │  - Speaker map  │
   └─────────────────┘
```

---

## Project Structure

```
scribe/
├── backend/              # Python FastAPI + ML Pipeline
│   ├── src/
│   │   ├── websocket_server.py   # WebSocket endpoint
│   │   ├── pipeline.py           # ML orchestration
│   │   ├── asr.py                # Faster-Whisper wrapper
│   │   ├── diarization.py        # Diart wrapper
│   │   ├── vad.py                # Silero VAD
│   │   └── alignment.py          # Temporal alignment
│   ├── tests/
│   ├── Dockerfile                # Multi-stage (dev/prod)
│   └── requirements.txt
│
├── frontend/             # Vite + React + TypeScript
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── hooks/                # useWebSocket, useAudioCapture
│   │   ├── lib/                  # WebSocket client, audio capture
│   │   ├── store/                # Zustand stores
│   │   └── utils/                # Hallucination filter, etc.
│   ├── Dockerfile                # Multi-stage (dev/prod)
│   ├── nginx.conf                # Production serving
│   └── package.json
│
├── docker-compose.yml        # Development orchestration
├── docker-compose.prod.yml   # Production orchestration
├── Makefile                  # Command shortcuts
├── DOCKER.md                 # Comprehensive Docker guide
└── CLAUDE.md                 # AI assistant instructions
```

---

## Development (Local - No Docker)

If you prefer to run services locally without Docker:

### Backend Setup

```bash
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -v

# Start server
python -m src.websocket_server
```

**Backend will be available at:** http://localhost:8000

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run tests
npm test

# Start dev server
npm run dev
```

**Frontend will be available at:** http://localhost:5173

---

## Docker Commands Reference

| Command | Description |
|---------|-------------|
| `make up` | Start development environment |
| `make down` | Stop all containers |
| `make restart` | Restart all containers |
| `make logs` | Tail logs from all services |
| `make shell-backend` | Open shell in backend container |
| `make test` | Run all tests |
| `make prod-up` | Start production environment |
| `make clean` | Remove containers and networks |

See **[DOCKER.md](DOCKER.md)** for complete documentation.

---

## Testing

### Backend Tests
```bash
# In Docker
make test-backend

# Local
cd backend
pytest -v --cov=src
```

**Coverage:** 80%+ required

### Frontend Tests
```bash
# In Docker
make test-frontend

# Local
cd frontend
npm test -- --run
```

**Test Suites:**
- Component tests (React Testing Library)
- Hook tests (custom hooks)
- Library tests (WebSocket client, audio capture)
- Store tests (Zustand)

---

## Performance

**Expected Latency (RTX 3060, large-v2 model, INT8):**
- End-to-end: 2-4 seconds (audio → displayed transcript)
- Real-Time Factor (RTF): 0.3-0.5 (3-5x faster than real-time)

**Expected Latency (CPU, base model):**
- End-to-end: 8-12 seconds
- Real-Time Factor (RTF): 1.5-2.0 (slower than real-time)

**Hardware Requirements:**
- **Minimum (CPU)**: 4-core CPU, 8GB RAM, 10GB disk
- **Recommended (GPU)**: RTX 3060+ (12GB VRAM), 16GB RAM, 20GB disk

---

## Roadmap

- [x] **Phase 1**: Backend inference engine (file-based I/O)
- [x] **Phase 2**: Frontend audio capture UI
- [x] **Phase 3**: WebSocket integration + real-time streaming
- [x] **Phase 4**: Docker containerization with hot reloading
- [ ] **Phase 5**: Optimization (prompt engineering, hallucination guard)
- [ ] **Phase 6**: Session management (save/load, export to PDF/Markdown)
- [ ] **Phase 7**: Semantic search ("When did we meet the blacksmith?")

---

## Contributing

**Development Workflow:**
1. Fork repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Make changes with TDD (write tests first)
4. Ensure all tests pass: `make test`
5. Commit: `git commit -m "feat: add amazing feature"`
6. Push: `git push origin feature/amazing-feature`
7. Open Pull Request

**Commit Message Convention:**
- `feat:` - New feature
- `fix:` - Bug fix
- `chore:` - Maintenance tasks
- `test:` - Add/update tests
- `docs:` - Documentation updates

---

## License

[Add your license here]

---

## Acknowledgments

- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - Optimized Whisper implementation
- [Diart](https://github.com/juanmc2005/diart) - Streaming speaker diarization
- [Silero VAD](https://github.com/snakers4/silero-vad) - Voice activity detection
- [OpenAI Whisper](https://github.com/openai/whisper) - Base transcription model

---

## Support

- **Documentation**: See [DOCKER.md](DOCKER.md) for Docker setup
- **Issues**: Report bugs via GitHub Issues
- **Discussions**: Ask questions in GitHub Discussions

---

**Happy transcribing! 🎲🎙️**
