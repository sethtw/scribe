1. Technology Stack & Architecture Decisions
Based on the performance benchmarks in the report, we are locking in the following stack to balance latency with accuracy on consumer hardware (aiming for RTX 30xx series compatibility).

Frontend (The Client):

Framework: React with Vite & TypeScript (for type safety on complex audio state management).

Audio Engine: Native Web Audio API. We need a custom AudioWorklet to handle mixing the local microphone (User voice) with system audio (Discord/Game music) before streaming.

Communication: WebSockets (Socket.io or raw ws) for full-duplex audio streaming and receiving text updates.

Backend (The Server):

Runtime: Python 3.10+ (Essential for the ML ecosystem).

API Layer: FastAPI (High performance, native async support for WebSockets).

Orchestration: A producer-consumer queue architecture to decouple audio packet reception from inference processing.

AI Pipeline (The Brain):

VAD (Gatekeeper): Silero VAD. Decision: We will use this strictly to discard silence packets before they hit the GPU to save resources.

ASR (Ears): Faster-Whisper (CTranslate2) with INT8 quantization. Decision: We will standardize on the large-v2 model but allow fallback to medium for lower-end cards.

Diarization (Identity): Diart. Decision: We will use streaming clustering. We need a "Speaker Profile" UI where users can map the system's Speaker_001 to "Dungeon Master" in real-time.

2. Development Plan
We will execute this in four 2-week sprints to reach an MVP (Minimum Viable Product).

Phase 1: The Inference Engine (Backend Core)
Goal: A Python script that takes a raw audio stream and outputs recognized text with speaker labels.

Task 1.1: Set up the Python environment with CTranslate2 and CUDA drivers.

Task 1.2: Implement the Silero VAD filter. Create a buffer that drops audio chunks if no voice is detected for >200ms.

Task 1.3: Integrate Faster-Whisper. Create a benchmark script to measure RTF (Real-Time Factor) on our dev machines.

Task 1.4: Implement Diart for streaming diarization.

Challenge: Streaming diarization often "corrects" itself (e.g., "Speaker A said... wait, actually that was Speaker B").

Solution: Implement a "committed vs. tentative" transcript logic. We only show the user text once the model is >90% sure of the speaker, or we update the UI dynamically.

Phase 2: Audio Capture & Streaming (Frontend)
Goal: A React app that can capture microphone + system audio and stream it to the backend.

Task 2.1: Initialize Vite React project.

Task 2.2: Build the Audio Mixer.

Use navigator.mediaDevices.getUserMedia for the Mic.

Use navigator.mediaDevices.getDisplayMedia (screen share with audio) to capture Discord/Spotify audio.

Merge these into a single mono channel (16kHz sample rate) to match Whisper's requirement.

Task 2.3: Implement WebSocket client to stream Float32Array audio chunks to the backend.

Phase 3: Integration & The "Scribe" UI
Goal: Connect frontend to backend and display live text.

Task 3.1: Build the Live Log UI.

Design a chat-like interface. High contrast, dark mode (standard for VTT users).

Create a "Context Header" component where the DM can input the Initial Prompt (e.g., "Context: D&D, Faerun, Goblin, Saving Throw") to prime the model.

Task 3.2: Speaker Mapping Interface.

When Speaker_001 first appears, pop up a modal or sidebar asking "Who is this?" (e.g., map to "Grog the Barbarian").

Persist these mappings for the session duration.

Phase 4: Optimization & Fantasy Tuning
Goal: Reduce hallucinations and handle "D&D jargon."

Task 4.1: Prompt Engineering Module. Implement a feature that auto-injects the initial_prompt into Faster-Whisper based on the campaign notes.

Task 4.2: Hallucination Guard. If the VAD detects silence but Whisper outputs text (common with "Subtitle by..." or "Thank you"), implement a text filter to discard these known hallucinations.

Task 4.3: Packaging. Create a docker-compose file or a one-click installer (using something like PyInstaller) so users don't need to know Python to run the server.

3. Critical Path Risks
Latency: If the GPU cannot keep up, the audio buffer will grow, and the transcript will lag behind reality.

Mitigation: Implement a "catch-up" mechanism that switches to a smaller model (e.g., small.en) if the buffer exceeds 5 seconds.

Crosstalk: D&D players shout over each other.

Mitigation: This is the hardest problem. We will accept that simultaneous speech might result in a single transcription. We will rely on Diart to separate speakers during rapid turn-taking, but true overlapping speech separation is out of scope for MVP.
