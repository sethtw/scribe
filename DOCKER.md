# Session Scribe - Docker Guide

Complete guide for running Session Scribe in Docker with hot reloading, GPU support, and production deployment.

## Table of Contents

- [Quick Start](#quick-start)
- [Prerequisites](#prerequisites)
- [Architecture](#architecture)
- [Development Workflow](#development-workflow)
- [Production Deployment](#production-deployment)
- [GPU Support](#gpu-support)
- [Troubleshooting](#troubleshooting)
- [Advanced Configuration](#advanced-configuration)

---

## Quick Start

**Start development environment:**
```bash
make up
```

**Access the application:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Health Check: http://localhost:8000/health

**View logs:**
```bash
make logs
```

**Stop containers:**
```bash
make down
```

---

## Prerequisites

### Required Software

1. **Docker Engine 24.0+**
   - Windows: [Docker Desktop](https://www.docker.com/products/docker-desktop/)
   - macOS: [Docker Desktop](https://www.docker.com/products/docker-desktop/)
   - Linux: [Docker Engine](https://docs.docker.com/engine/install/)

2. **Docker Compose V2** (included with Docker Desktop)
   ```bash
   docker compose version  # Should show 2.x.x
   ```

3. **Make** (GNU Make)
   - Linux/macOS: Pre-installed
   - Windows: Install via [Chocolatey](https://chocolatey.org/): `choco install make`
   - Or use Git Bash (includes make)

### Optional (for GPU acceleration)

4. **NVIDIA GPU with CUDA support**
   - GPU: NVIDIA RTX 3060 or better (12GB+ VRAM recommended)
   - Driver: Latest NVIDIA drivers (525.60.11+ for Linux, 527.41+ for Windows)

5. **NVIDIA Container Toolkit**
   - **Linux**: [Installation Guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)
   - **Windows**: Docker Desktop with WSL2 + NVIDIA drivers (auto-configured)
   - **macOS**: Not supported (use CPU mode)

---

## Architecture

### Container Structure

```
┌─────────────────────────────────────────────┐
│              Host Machine                    │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │  Frontend Container (Node 20 Alpine)   │ │
│  │  - Vite dev server (HMR)               │ │
│  │  - React + TypeScript                  │ │
│  │  - Port: 5173                          │ │
│  └────────────────────────────────────────┘ │
│                    │                         │
│                    │ WebSocket (ws://)       │
│                    ▼                         │
│  ┌────────────────────────────────────────┐ │
│  │  Backend Container (CUDA + Python)     │ │
│  │  - FastAPI WebSocket server            │ │
│  │  - ML Pipeline (GPU accelerated)       │ │
│  │  - Port: 8000                          │ │
│  └────────────────────────────────────────┘ │
│                                              │
│  Volumes:                                    │
│  - scribe-backend-cache (model cache)       │
│  - scribe-frontend-node-modules             │
└─────────────────────────────────────────────┘
```

### Multi-Stage Builds

Both services use multi-stage Dockerfiles for optimal caching and image size:

**Backend Stages:**
1. `base` - CUDA runtime + Python 3.11
2. `dependencies` - Install Python packages
3. `development` - Hot reloading with uvicorn
4. `production` - Optimized runtime with multiple workers

**Frontend Stages:**
1. `base` - Node.js setup
2. `dependencies` - Install npm packages
3. `development` - Vite dev server with HMR
4. `builder` - Production build
5. `production` - Nginx serving static files

---

## Development Workflow

### Starting the Environment

```bash
# Start all services (with logs)
make up

# Or start in detached mode
docker-compose up -d

# View logs after starting
make logs
```

**Verify everything is running:**
```bash
make status
```

Expected output:
```
📊 Container Status:
NAME                   IMAGE                  STATUS         PORTS
scribe-backend-dev     backend:development    Up 2 minutes   0.0.0.0:8000->8000/tcp
scribe-frontend-dev    frontend:development   Up 2 minutes   0.0.0.0:5173->5173/tcp
```

### Hot Reloading

**Backend (Python):**
- Edit any `.py` file in `backend/src/`
- Uvicorn auto-reloads the server (~2 seconds)
- Check logs: `make logs-backend`

**Frontend (React):**
- Edit any `.tsx` or `.ts` file in `frontend/src/`
- Vite HMR updates browser instantly (<1 second)
- Check logs: `make logs-frontend`

### Running Tests

```bash
# Backend tests (pytest)
make test-backend

# Frontend tests (Vitest)
make test-frontend

# All tests
make test
```

### Shell Access

```bash
# Backend shell (for debugging, manual model downloads, etc.)
make shell-backend

# Inside container:
python -c "import torch; print(torch.cuda.is_available())"  # Check GPU
python -m src.cli info  # Show model info

# Frontend shell
make shell-frontend

# Inside container:
npm run build  # Manual build
ls -la node_modules/  # Check dependencies
```

### Restarting Services

```bash
# Restart both services
make restart

# Restart individual services
make restart-backend
make restart-frontend
```

### Rebuilding Images

```bash
# Rebuild all images (preserves cache layers)
make build

# Clean rebuild (no cache)
make rebuild
```

---

## Production Deployment

### Building Production Images

```bash
# Build optimized production images
make prod-build
```

This creates:
- `scribe-backend:latest` - Multi-worker FastAPI with optimized Python
- `scribe-frontend:latest` - Nginx serving minified React bundle

### Starting Production Environment

```bash
make prod-up
```

**Access:**
- Frontend: http://localhost:80
- Backend: http://localhost:8000

**Differences from development:**
- No hot reloading (code baked into images)
- Optimized builds (minified JS, smaller images)
- Multiple backend workers (4 processes)
- Nginx gzip compression + caching
- Resource limits enforced

### Stopping Production

```bash
make prod-down
```

### Production on Remote Server

**1. Copy project to server:**
```bash
scp -r scribe/ user@server:/opt/scribe/
```

**2. SSH into server and build:**
```bash
cd /opt/scribe
make prod-build
```

**3. Start services:**
```bash
make prod-up
```

**4. Setup reverse proxy (optional):**
Use nginx/Caddy/Traefik to handle SSL and domain routing:
```nginx
# /etc/nginx/sites-available/scribe
server {
    listen 443 ssl http2;
    server_name transcribe.example.com;

    location / {
        proxy_pass http://localhost:80;
    }

    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

---

## GPU Support

### Verifying GPU Access

**1. Check NVIDIA drivers (host machine):**
```bash
nvidia-smi
```

**2. Check GPU in container:**
```bash
make shell-backend
python -c "import torch; print(torch.cuda.is_available())"
```

Expected: `True`

**3. Check GPU usage during transcription:**
```bash
# In another terminal while processing audio
nvidia-smi -l 1  # Update every 1 second
```

### Windows (WSL2) GPU Setup

Docker Desktop on Windows automatically passes through GPUs to WSL2 containers:

1. Install latest NVIDIA drivers (Windows host)
2. Enable WSL2 in Docker Desktop settings
3. GPU passthrough works automatically (no additional config)

**Verify:**
```bash
wsl
cd /mnt/c/repos/scribe
make shell-backend
python -c "import torch; print(torch.cuda.is_available())"
```

### Linux GPU Setup

**1. Install NVIDIA Container Toolkit:**
```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

**2. Verify:**
```bash
docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi
```

### Running Without GPU

If GPU is not available, the backend automatically falls back to CPU mode:

**Option 1: Comment out GPU config in docker-compose.yml:**
```yaml
# deploy:
#   resources:
#     reservations:
#       devices:
#         - driver: nvidia
#           count: all
#           capabilities: [gpu]
```

**Option 2: Use smaller Whisper model (faster on CPU):**
Edit `backend/src/config.py`:
```python
MODEL_SIZE = "base"  # Instead of "large-v2"
```

---

## Troubleshooting

### Issue: Containers won't start

**Check logs:**
```bash
docker-compose logs
```

**Common causes:**
- Ports 8000 or 5173 already in use
  ```bash
  # Windows
  netstat -ano | findstr "8000"
  taskkill /PID <pid> /F

  # Linux/Mac
  lsof -ti:8000 | xargs kill -9
  ```
- Docker daemon not running
- Insufficient disk space (images are large)

### Issue: Hot reloading not working (Windows/Mac)

**Cause:** Docker volume mounting on Windows/Mac doesn't trigger native file system events.

**Solution:** Enable polling (already configured in `vite.config.ts`):
```typescript
watch: {
  usePolling: true,
  interval: 1000,
}
```

**Verify polling is active:**
```bash
make logs-frontend
# Should show: "file change detected via polling"
```

### Issue: GPU not detected in container

**Check:**
1. Host GPU available: `nvidia-smi`
2. NVIDIA Container Toolkit installed (Linux)
3. GPU config not commented out in docker-compose.yml
4. Docker restart after toolkit install: `sudo systemctl restart docker`

**Test GPU passthrough:**
```bash
docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi
```

### Issue: "Cannot connect to WebSocket" in browser

**Causes:**
1. Backend not started yet (check: `make logs-backend`)
2. Backend crashed during startup (check logs for errors)
3. CORS issues (backend should allow all origins in dev)
4. Wrong WebSocket URL

**Debug:**
```bash
# Check backend is responding
curl http://localhost:8000/health

# Expected: {"status":"healthy","active_connections":0,"audio_queue_size":0}

# Check WebSocket endpoint
wscat -c ws://localhost:8000/ws
# (Install: npm install -g wscat)
```

### Issue: Model downloads take forever

**Cause:** Faster-Whisper downloads ~3GB on first run.

**Solution: Pre-download models:**
```bash
make shell-backend
python -c "from faster_whisper import WhisperModel; WhisperModel('large-v2', device='cpu')"
exit

# Models now cached in backend-cache volume (persists across restarts)
```

### Issue: Out of memory during transcription

**Causes:**
1. GPU VRAM insufficient (need 12GB+ for large-v2)
2. Too many workers in production (4 workers = 4x memory)

**Solutions:**
```bash
# Option 1: Use smaller model
# Edit backend/src/config.py:
MODEL_SIZE = "medium"  # ~1.5GB VRAM

# Option 2: Reduce workers (production only)
# Edit docker-compose.prod.yml:
CMD ["uvicorn", "...", "--workers", "2"]  # Instead of 4

# Option 3: Use INT8 quantization (already default)
# Edit backend/src/config.py:
COMPUTE_TYPE = "int8"  # Already set
```

---

## Advanced Configuration

### Environment Variables

**Backend (docker-compose.yml):**
```yaml
environment:
  - PYTHONUNBUFFERED=1          # Don't buffer stdout (see logs immediately)
  - DEVICE=auto                  # auto | cuda | cpu
  - LOG_LEVEL=info               # debug | info | warning | error
  - MODEL_SIZE=large-v2          # base | small | medium | large-v2
  - COMPUTE_TYPE=int8            # int8 | float16 | float32
```

**Frontend (docker-compose.yml):**
```yaml
environment:
  - NODE_ENV=development
  - VITE_BACKEND_URL=ws://backend:8000
  - CHOKIDAR_USEPOLLING=true    # Enable file watching in Docker
```

### Custom Makefile Commands

Add to `Makefile`:
```makefile
# Download models without starting services
download-models:
	docker-compose run --rm backend python -c "from faster_whisper import WhisperModel; WhisperModel('large-v2')"

# Backup volumes
backup:
	docker run --rm -v scribe-backend-cache:/data -v $(PWD):/backup ubuntu tar czf /backup/models-backup.tar.gz /data
```

### Volume Management

**List volumes:**
```bash
docker volume ls | grep scribe
```

**Inspect volume:**
```bash
docker volume inspect scribe-backend-cache
```

**Backup models:**
```bash
docker run --rm -v scribe-backend-cache:/data -v $(PWD):/backup ubuntu \
    tar czf /backup/models-backup.tar.gz -C /data .
```

**Restore models:**
```bash
docker run --rm -v scribe-backend-cache:/data -v $(PWD):/backup ubuntu \
    tar xzf /backup/models-backup.tar.gz -C /data
```

### Resource Limits

Edit `docker-compose.yml` to limit resources:
```yaml
deploy:
  resources:
    limits:
      cpus: '4'         # Max 4 CPU cores
      memory: 8G        # Max 8GB RAM
    reservations:
      memory: 4G        # Reserve 4GB minimum
```

---

## Makefile Command Reference

| Command | Description |
|---------|-------------|
| `make help` | Show all available commands |
| `make up` | Start development environment (with logs) |
| `make down` | Stop all containers |
| `make restart` | Restart all containers |
| `make logs` | Tail logs from all services |
| `make build` | Rebuild images (cached) |
| `make rebuild` | Clean rebuild (no cache) |
| `make test` | Run all tests |
| `make shell-backend` | Open backend shell |
| `make prod-up` | Start production environment |
| `make clean` | Remove containers and networks |
| `make clean-volumes` | Remove all volumes (⚠️ destroys data) |

---

## Performance Benchmarks

**Expected latency (RTX 3060, large-v2 model, INT8):**
- Audio chunk → Transcript: 2-4 seconds
- Real-Time Factor (RTF): 0.3-0.5 (3-5x faster than real-time)

**Expected latency (CPU, base model):**
- Audio chunk → Transcript: 8-12 seconds
- Real-Time Factor (RTF): 1.5-2.0 (slower than real-time)

**Image sizes:**
- Backend development: ~8GB
- Backend production: ~7GB
- Frontend development: ~1GB
- Frontend production: ~50MB

---

## Further Reading

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/overview.html)
- [Faster-Whisper GitHub](https://github.com/guillaumekln/faster-whisper)
- [Vite Docker Guide](https://vitejs.dev/guide/static-deploy.html#docker)
