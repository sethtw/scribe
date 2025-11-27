# Session Scribe Backend - Multi-Stage Dockerfile
# Supports GPU acceleration via NVIDIA CUDA runtime

# ==============================================================================
# Stage 1: Base - CUDA runtime with Python 3.11
# ==============================================================================
FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04 AS base

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies and Python 3.11
RUN apt-get update && apt-get install -y \
    software-properties-common \
    curl \
    git \
    build-essential \
    libsndfile1 \
    ffmpeg \
    && add-apt-repository ppa:deadsnakes/ppa \
    && apt-get update \
    && apt-get install -y \
    python3.11 \
    python3.11-dev \
    python3.11-venv \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.11 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1 \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1

# Upgrade pip
RUN python3 -m pip install --no-cache-dir --upgrade pip setuptools wheel

# Set working directory
WORKDIR /app

# ==============================================================================
# Stage 2: Dependencies - Install Python packages
# ==============================================================================
FROM base AS dependencies

# Copy requirements first for layer caching
COPY requirements.txt .

# Install Python dependencies
# Note: torch with CUDA support is installed from PyPI
RUN pip install --no-cache-dir -r requirements.txt

# ==============================================================================
# Stage 3: Development - Hot reloading with uvicorn
# ==============================================================================
FROM dependencies AS development

# Copy source code
COPY . .

# Set environment variables for development
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEVICE=auto

# Expose WebSocket port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run with auto-reload for development
CMD ["uvicorn", "src.websocket_server:app", "--reload", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"]

# ==============================================================================
# Stage 4: Production - Optimized runtime
# ==============================================================================
FROM dependencies AS production

# Copy only necessary source files (no tests, docs, scripts)
COPY src/ ./src/
COPY pyproject.toml .

# Create non-root user for security
RUN useradd -m -u 1000 scribe && chown -R scribe:scribe /app
USER scribe

# Set environment variables for production
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEVICE=auto

# Expose WebSocket port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run with multiple workers for production
CMD ["uvicorn", "src.websocket_server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4", "--log-level", "warning"]
