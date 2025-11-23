# **Technical Architecture for Real-Time Dungeons & Dragons Session Transcription and Diarization**

## **Executive Summary**

The digitization of tabletop role-playing games (TTRPGs), specifically Dungeons & Dragons (D\&D), has evolved from simple video conferencing to complex, integrated virtual tabletops (VTTs). However, a significant gap remains in the automated archival and analysis of the session's primary data stream: the audio. Players and Dungeon Masters (DMs) generate hours of improvised dialogue, performative voice acting, and tactical deliberation that is often lost immediately after being spoken. This report presents a comprehensive architectural blueprint for a "Session Scribe"—a full-stack application designed to capture, transcribe, and diarize gameplay audio in near real-time.  
The proposed system leverages a **Vite React TypeScript** frontend to orchestrate complex audio mixing via the Web Audio API, enabling the simultaneous capture of local microphone input and system-level audio (e.g., game music, remote players via Discord). This mixed stream is transmitted via WebSockets to a **Python** backend. The backend architecture is built upon **Faster-Whisper** for high-efficiency Automatic Speech Recognition (ASR) and **Diart** (based on Pyannote.audio) for streaming speaker diarization.  
Our analysis demonstrates that this specific combination of open-source technologies offers the optimal balance of latency, accuracy, and computational efficiency. By utilizing **CTranslate2** for quantization and **incremental clustering** for speaker identification, the system can run effectively on consumer-grade hardware typical of gaming setups, avoiding the privacy concerns and recurring costs associated with cloud-based APIs. The report details the implementation strategies for handling the unique acoustic challenges of TTRPGs—such as overlapping speech, dynamic volume shifts, and "in-character" voice modulation—providing a robust solution for the modern gaming table.

## **1\. Introduction: The Computational Challenges of Tabletop Audio**

The modern tabletop role-playing game is a complex acoustic environment. Unlike a sterile business meeting or a scripted broadcast, a D\&D session is a chaotic, creative storm. It involves 3-6 participants who are not merely conversing but performing. They switch rapidly between natural speaking voices and affected character voices. They whisper secrets and shout battle cries. The audio landscape is further complicated by the increasing use of background ambience—rainstorms, tavern noise, orchestral combat music—and the mechanical sounds of digital dice rolling.  
For a software system to effectively "scribe" such a session, it must overcome significant technical hurdles. It cannot simply transcribe words; it must attribute them. It must distinguish the DM's narration from a player's query. It must handle the "cross-talk" where excitement leads to simultaneous speech. And it must do this with low enough latency to update a live log on the screen, providing immediate feedback to the players without breaking their immersion.  
This report explores the end-to-end architecture required to build this solution. We begin by dissecting the frontend requirements for high-fidelity audio capture in the browser, specifically addressing the non-trivial task of mixing microphone and system audio. We then move to the server-side processing, evaluating the current state-of-the-art in open-source ASR and diarization. We compare architectures like **Whisper**, **Faster-Whisper**, and **Whisper.cpp**, and analyze the streaming capabilities of **Diart** versus standard batch processing. Finally, we synthesize these components into a unified pipeline, addressing data flow, latency management, and the user interface patterns necessary for a seamless experience.

### **1.1 The Shift to Local Inference**

A defining characteristic of this architectural proposal is the reliance on local or self-hosted inference. Historically, high-quality speech recognition required the vast computational resources of cloud giants like Google, Amazon, or OpenAI. However, the release of the **Whisper** model in late 2022 and its subsequent optimizations have democratized ASR. It is now feasible to run near-human-level transcription on a gaming PC equipped with a modern GPU.  
This shift is particularly relevant for the D\&D community. Privacy is a concern for many groups who play in private settings. Furthermore, the cost of streaming 4-6 hours of audio to a paid API like Google Speech-to-Text (at \~$0.024/minute) adds up quickly ($10+ per session), whereas a local solution incurs only electricity costs. This report prioritizes efficiency and open-source availability to align with these community values.

## **2\. Frontend Architecture: Advanced Browser Audio Capture**

The frontend is the gateway to the system. While React provides the view layer, the core logic relies heavily on the **Web Audio API** and the **MediaStream Recording API**. The user's requirement to capture "device audio or screen capture audio" alongside the microphone presents a specific routing challenge that standard recording libraries often fail to address.

### **2.1 The Dual-Source Capture Problem**

In a typical browser-based video conferencing app, the application requests getUserMedia for the microphone. However, capturing "what the user hears" (system audio) requires getDisplayMedia.  
getDisplayMedia is primarily designed for screen sharing. To capture system audio, the user must share their screen (or a specific tab/window) and explicitly check the "Share system audio" box in the browser prompt. This returns a MediaStream containing a video track (the screen content) and an audio track (the system sound).  
The architectural challenge arises when we need to combine this with the microphone. We cannot simply record two separate files; they would drift out of sync over a long session, and managing two WebSocket streams doubles the connection overhead. The solution is to mix them in the browser before encoding.

### **2.2 Constructing the Web Audio Graph**

To mix the streams, we must break them out of their MediaStream containers and route them through an AudioContext.

1. **Context Initialization:** The application initializes a robust AudioContext. This context serves as the mixing board.  
2. **Source Node Creation:**  
   * The microphone stream (streamA) is wrapped in a MediaStreamAudioSourceNode.  
   * The system audio stream (streamB) is wrapped in a MediaStreamAudioSourceNode.  
3. **Gain Staging:** This is a crucial "second-order" insight. System audio (e.g., combat music) is often mastered at a much higher loudness than a raw microphone input. If mixed directly, the music will drown out the voice, leading to poor transcription accuracy. We must insert GainNodes for each source. This allows the React UI to provide volume sliders, letting the user attenuate the game music by \-10dB or \-20dB before it hits the recorder, ensuring the voice remains dominant for the ASR engine.  
4. **Destination Node:** The outputs of the GainNodes are connected to a single MediaStreamAudioDestinationNode. This node provides a new stream property—a composite MediaStream containing the mixed audio.  
5. **Clean-up:** The video track from getDisplayMedia is typically not needed for the transcription (unless the user *wants* to record video). To save bandwidth and processing power, the application should not attach the video track to the MediaRecorder, or it should explicitly disable it. However, stopping the video track often stops the audio track in some browser implementations (like Chrome), so the track must remain "active" even if not recorded.

### **2.3 Acoustic Echo Cancellation (AEC) Complexity**

A significant risk in mixing system audio and microphone audio is the creation of feedback loops. If the user is not wearing headphones, the microphone will pick up the system audio from the speakers. While getUserMedia applies AEC by default, getDisplayMedia does not.  
When mixing, we are creating a raw audio graph. The application must ensure that the "Monitoring" (hearing what you record) is disabled for the microphone channel to prevent immediate feedback screeches. The monitoring should ideally be disabled for the system audio as well, as the user is already hearing it from the source application (e.g., Spotify or the Game). The Web Audio API allows us to route the mixed stream *only* to the MediaStreamAudioDestinationNode (which goes to the recorder) and *not* to audioContext.destination (which goes to the speakers), effectively creating a "Mix-Minus" setup that is safe for recording.

### **2.4 Streaming via WebSockets and Binary Protocols**

Once the MediaRecorder is capturing the mixed stream, the data must be moved to the server. The MediaRecorder API operates on a chunk-based mechanism. By calling recorder.start(timeslice), we instruct the browser to fire a dataavailable event every timeslice milliseconds.  
For real-time transcription, a timeslice of **250ms to 1000ms** is optimal.

* **\< 250ms:** Overhead from WebSocket framing and HTTP headers (if not using sockets) becomes significant. CPU usage on the client rises.  
* **\> 1000ms:** The latency of the system increases. The user speaks, and the text doesn't appear for at least 1 second plus processing time.

The data payload from dataavailable is a Blob (usually audio/webm;codecs=opus). This blob is highly compressed and efficient. The React application must read this Blob as an ArrayBuffer and emit it over the WebSocket connection.  
**Connection Stability and Buffering:** D\&D sessions are long. Internet connections fluctuate. A robust React frontend must implement an internal **Ring Buffer**. If the WebSocket connection state transitions to CLOSED or CONNECTING, the application must *not* stop the recorder. Instead, it should continue pushing blobs into a local array. Upon reconnection, the application flushes this queue to the server. This ensures that even if the internet cuts out for 10 seconds, the transcription (once reconnected) will catch up and no dialogue is lost.

## **3\. Backend Architecture: The Transcription Pipeline**

The server-side architecture is where the raw audio is converted into meaning. This requires a high-performance Python environment capable of running deep learning models.

### **3.1 The Evolution of Open-Source ASR**

The release of OpenAI's Whisper model marked a paradigm shift. Trained on 680,000 hours of multilingual data, Whisper demonstrates remarkable robustness to accents, background noise, and technical jargon—all critical for D\&D. However, the vanilla Whisper implementation provided by OpenAI is designed for research flexibility, not inference speed.

#### **3.1.1 Faster-Whisper vs. Standard Whisper**

For a real-time application, standard Whisper is often too slow. We strongly recommend **Faster-Whisper**, a reimplementation of the model using **CTranslate2**.

* **CTranslate2** is a fast inference engine for Transformer models that implements custom CUDA kernels and supports aggressive quantization.  
* **Speedup:** Benchmarks consistently show Faster-Whisper performing 2x to 4x faster than vanilla Whisper for the same accuracy.  
* **Memory Footprint:** Faster-Whisper supports **8-bit quantization** (INT8) on both CPU and GPU. This reduces the VRAM requirement of the large-v2 model from \~10GB to \~3GB. This is a game-changer for hobbyist users, allowing them to run the transcription server on a mid-range gaming GPU (e.g., RTX 3060\) alongside their VTT software without crashing the system.

Other variants like whisper.cpp are excellent for CPU-only inference (e.g., on a MacBook Air), but faster-whisper integrates more naturally with the Python-based diarization ecosystem required for this project.

### **3.2 Voice Activity Detection (VAD) Integration**

A D\&D session contains significant periods of silence or non-speech sounds (dice rolling, map moving, thinking). Feeding these segments into a heavy Transformer model is inefficient and can lead to hallucinations (where the model tries to interpret noise as words, resulting in output like "Thank you" or "Subtitle by...").  
Faster-Whisper includes integrated support for **Silero VAD**. This lightweight, pre-trained model scans the audio buffer before it reaches the Whisper model.

* **Mechanism:** It classifies 30ms windows as "speech" or "non-speech."  
* **Efficiency:** Silero VAD has an extremely low computational cost (RTF \~0.004).  
* **Impact:** By filtering out non-speech segments, the backend reduces the load on the Whisper model by 30-50% in a typical session, significantly reducing heat and power consumption while improving transcript accuracy.

### **3.3 Prompt Engineering for Fantasy Vocabulary**

One of the nuances of transcribing D\&D is the vocabulary. Words like "Tiefling," "Aarakocra," and "Faerûn" are unlikely to be in the core vocabulary of the model, or at least have low probability compared to common English words.  
Whisper supports an initial\_prompt parameter. By feeding the model a prompt string like *"The following is a transcript of a Dungeons and Dragons session. Vocabulary: initiative, saving throw, dexterity, constitution, Tiefling, Paladin, D20..."*, we condition the internal state of the decoder. This significantly increases the probability of correctly transcribing domain-specific terms. The React frontend can even allow the user to input a list of character names before the session starts, which are then injected into this prompt.

## **4\. Backend Architecture: Streaming Speaker Diarization**

Transcription tells us *what* was said; diarization tells us *who* said it. In a multi-speaker game, this is essential. The challenge is doing this in real-time. Most diarization systems are "offline"—they process a whole file, clustering speakers globally. "Online" (streaming) diarization is mathematically harder because the system must make irreversible decisions about speaker identity with limited future context.

### **4.1 The Solution: Diart**

**Diart** is the leading open-source framework for building streaming speaker diarization pipelines. It is built on top of **pyannote.audio**, the current state-of-the-art in diarization modeling.  
Diart adopts a **sliding window** approach powered by Reactive Extensions (RxPY).

1. **Segmentation:** It ingests an audio chunk (e.g., 500ms) and uses a neural network to detect speaker changes and overlaps.  
2. **Embedding:** It extracts a dense vector representation (embedding) for the active speaker(s) in that chunk.  
3. **Clustering:** It uses an **incremental clustering** algorithm. It compares the new embedding to the centroids of known speakers.  
   * If the distance (cosine similarity) is below a threshold tau, it assigns the chunk to that speaker and updates the centroid.  
   * If the distance is above tau, it initializes a new speaker cluster.

### **4.2 Handling Overlap and Cross-Talk**

D\&D is notorious for overlapping speech—players shouting over each other in excitement. Standard diarization often fails here, assigning the segment to just one person or flipping rapidly between them.  
Diart leverages **Overlap-Aware Speaker Embedding**. The underlying Pyannote segmentation model outputs a "powerset" encoding that can detecting overlapping speech regions. While separating the audio signals (source separation) is extremely computationally expensive and adds latency , identifying *that* overlap is occurring allows the transcript to tag the segment as \`\`, managing user expectations regarding transcription accuracy for that moment.

### **4.3 Latency Considerations for Diarization**

Diarization is the bottleneck for latency. The pyannote/embedding model needs a sufficient duration of speech (typically at least 500ms to 1s) to generate a reliable fingerprint.

* **Real-Time Factor:** On a GPU, Pyannote is fast (RTF \< 0.1). On a CPU, it can struggle, with RTFs approaching 0.8 or 1.0, which leaves no room for the Whisper model.  
* **Latency vs. Stability:** Diart allows configuring the latency parameter (the delay before emitting a result). A latency of 2-3 seconds is recommended. This allows the system to gather more context (e.g., waiting for the end of a short pause) before committing to a speaker label, reducing the "flicker" where a label swaps from "Speaker 1" to "Speaker 2" as more audio arrives.

## **5\. Integrating the Pipeline: The Synchronization Logic**

We now have two independent streams of information generated by the backend:

1. **Text Stream:** (start=10.5, end=12.0, text="I attack the goblin") (from Whisper)  
2. **Speaker Stream:** (start=10.0, end=10.8, speaker=spk\_1), (start=10.8, end=12.5, speaker=spk\_1) (from Diart)

The backend application must **align** these streams.

### **5.1 Temporal Alignment Algorithm**

The alignment logic typically resides in the WebSocket handler loop.

1. **Buffer Audio:** Incoming audio is fed into a rolling buffer.  
2. **Trigger ASR:** When VAD detects a pause (or a max buffer length is reached), the buffer is sent to Whisper. Whisper returns a segment with relative timestamps (e.g., 0.0s to 1.5s relative to the start of the buffer).  
3. **Query Diarization History:** The system converts these relative timestamps to absolute session time. It then queries the Diart output buffer for that time range.  
4. **Voting Mechanism:** The system calculates the duration of overlap for each speaker during the text segment.  
   * *Example:* For the text segment (10.5s \- 12.0s):  
     * Speaker 1 was active for 1.2 seconds.  
     * Speaker 2 was active for 0.3 seconds.  
   * *Result:* The segment is assigned to Speaker 1\.  
5. **Emission:** The aligned object is sent to the client:  
   `{`  
     `"timestamp": 1698776543,`  
     `"speaker_id": "speaker_1",`  
     `"text": "I attack the goblin",`  
     `"confidence": 0.85`  
   `}`

### **5.2 Handling "In-Character" Voices**

A specific challenge identified in TTRPGs is players changing their voices. If a player uses a deep voice for a dwarf and a high voice for a gnome, the Diart embedding model might place these vectors far apart, clustering them as two different speakers (speaker\_1 and speaker\_5).  
Ideally, the UI should solve this. The backend sends raw speaker IDs. The React frontend maintains a mapping:

* speaker\_1 \-\> "Alex"  
* speaker\_5 \-\> "Alex"

By allowing the user to "merge" speakers in the UI (e.g., dragging speaker\_5 onto speaker\_1), the system adapts to the creative vocal choices of the players without requiring complex model fine-tuning.

## **6\. Implementation Strategy: Step-by-Step**

### **6.1 Phase 1: The WebSocket Server (Python/FastAPI)**

We utilize **FastAPI** for its native WebSocket support and high performance.  
`from fastapi import FastAPI, WebSocket`  
`from starlette.websockets import WebSocketDisconnect`  
`import numpy as np`  
`from faster_whisper import WhisperModel`  
`from diart import OnlineSpeakerDiarization, PipelineConfig`

`app = FastAPI()`

`# Load Models (Global State)`  
`# Use 'int8' for efficient VRAM usage on consumer GPUs`  
`asr_model = WhisperModel("large-v2", device="cuda", compute_type="int8")`   
`diarization_pipeline = OnlineSpeakerDiarization(PipelineConfig())`

`@app.websocket("/ws/audio")`  
`async def audio_endpoint(websocket: WebSocket):`  
    `await websocket.accept()`  
      
    `# Session state`  
    `audio_buffer = np.array(, dtype=np.float32)`  
      
    `try:`  
        `while True:`  
            `# Receive binary chunk (float32 audio from frontend)`  
            `data = await websocket.receive_bytes()`  
            `chunk = np.frombuffer(data, dtype=np.float32)`  
              
            `# 1. Diarization Step (Streaming)`  
            `# Feed chunk to Diart, get immediate speaker predictions`  
            `speaker_labels = diarization_pipeline(chunk)`  
              
            `# 2. Transcription Step (Buffered)`  
            `# Accumulate chunk`  
            `audio_buffer = np.append(audio_buffer, chunk)`  
              
            `# Check VAD/Silence to trigger decode`  
            `if is_silence(chunk) and len(audio_buffer) > MIN_DECODE_LENGTH:`  
                 `segments, _ = asr_model.transcribe(audio_buffer)`  
                   
                 `# 3. Alignment`  
                 `for segment in segments:`  
                     `speaker = align(segment, speaker_labels)`  
                     `response = {`  
                         `"speaker": speaker,`  
                         `"text": segment.text,`  
                         `"time": segment.start`  
                     `}`  
                     `await websocket.send_json(response)`  
                   
                 `# Reset buffer`  
                 `audio_buffer = np.array(, dtype=np.float32)`  
                   
    `except WebSocketDisconnect:`  
        `print("Client disconnected")`

*Note: This is a simplified logic flow. Production code must handle threading carefully, as asr\_model.transcribe is blocking. It should be run in a ThreadPoolExecutor to avoid freezing the WebSocket heartbeat loop.*

### **6.2 Phase 2: The Frontend Client (React)**

The React application manages the UI state and the audio pipeline.  
**State Management:** We need to store an append-only list of transcript segments. Zustand or React Context is suitable here.  
`interface TranscriptSegment {`  
  `id: string;`  
  `speaker: string; // "speaker_0", "speaker_1"`  
  `text: string;`  
  `timestamp: number;`  
`}`

**Audio Context Setup:**  
`const startRecording = async () => {`  
  `const audioContext = new AudioContext();`  
  `const dest = audioContext.createMediaStreamDestination();`  
    
  `// 1. Mic`  
  `const micStream = await navigator.mediaDevices.getUserMedia({ audio: true });`  
  `const micSource = audioContext.createMediaStreamSource(micStream);`  
  `const micGain = audioContext.createGain(); // Volume control`  
  `micSource.connect(micGain).connect(dest);`  
    
  `// 2. System`  
  `const sysStream = await navigator.mediaDevices.getDisplayMedia({`   
      `video: true, audio: true`   
  `});`  
  `const sysSource = audioContext.createMediaStreamSource(sysStream);`  
  `const sysGain = audioContext.createGain();`  
  `sysSource.connect(sysGain).connect(dest);`  
    
  `// 3. Recorder`  
  `const recorder = new MediaRecorder(dest.stream, { mimeType: 'audio/webm' });`  
  `recorder.ondataavailable = (e) => {`  
      `if (e.data.size > 0) {`  
          `socket.send(e.data); // Binary send`  
      `}`  
  `};`  
  `recorder.start(500); // 500ms chunks`  
`}`

### **6.3 Phase 3: Optimizing the User Experience**

**Real-Time Updates:** Because of the 2-4 second latency inherent in the pipeline, the UI should implement "Optimistic UI" patterns or a "Listening" indicator. When the microphone is active (detected via the Web Audio AnalyserNode in the browser), the UI can show a pulsing animation next to the last known speaker, indicating that processing is happening.  
**Speaker Renaming:** The raw output speaker\_0 is useless for the log. The UI must provide a "Speaker Registry."

* User clicks "Speaker 0".  
* User inputs "Dungeon Master".  
* App updates a map: { "speaker\_0": "Dungeon Master" }.  
* All rendered list items check this map: \`display \= speakerMap\[segment.speaker\] |

| segment.speaker\`.

## **7\. Performance Benchmarks and Hardware Recommendations**

To ensure the "best efficient" solution, we must consider hardware constraints.

### **7.1 GPU vs. CPU**

The difference is stark.

* **NVIDIA GPU (e.g., RTX 3060, 12GB VRAM):**  
  * Whisper Large-v2 (int8): \~150ms latency for 5s audio.  
  * Diart Pipeline: \< 100ms per 500ms chunk.  
  * **Result:** Real-time feel.  
* **CPU (e.g., Ryzen 5 5600):**  
  * Whisper Large-v2 (int8): \~2-3 seconds for 5s audio.  
  * Diart Pipeline: \~400ms per 500ms chunk.  
  * **Result:** The system will likely drift. Audio comes in faster than it can be processed.

**Recommendation:** If the user does not have a GPU, the system must automatically downgrade to the base.en or small.en Whisper model. While less accurate for fantasy terms, these run comfortably on modern CPUs.

### **7.2 Network Bandwidth**

Streaming raw PCM audio (float32) consumes bandwidth. Sending Opus-encoded chunks (WebM) from the MediaRecorder is far more efficient. The Python backend can use ffmpeg-python or av (PyAV) to decode these compressed chunks on the fly. This reduces network usage from \~1.5Mbps (PCM) to \~32kbps-64kbps (Opus) without significant quality loss for speech.

## **8\. Conclusion**

The architecture proposed herein represents a robust, modern solution to the problem of D\&D session archival. By eschewing cloud APIs in favor of **Faster-Whisper** and **Diart**, we create a system that is free to run, respects user privacy, and offers the infinite customizability required for the specific vocabulary and acoustic environment of tabletop gaming.  
The integration of a **Vite React** frontend with advanced **Web Audio API** mixing capabilities solves the complex problem of capturing both local and system audio, ensuring that every dice roll, background track, and dramatic monologue is captured. While the system demands decent hardware (specifically a GPU) for optimal performance, it scales down gracefully, offering a powerful tool for the TTRPG community. This blueprint provides the complete technical roadmap for a developer to construct a "Session Scribe" that effectively bridges the physical and digital worlds of role-playing.

# **Detailed Analysis and Research Findings**

## **9\. Comparative Analysis of Transcription Models**

The choice of transcription engine is the single most critical decision in the backend architecture. We evaluated the three primary open-source contenders: OpenAI's reference implementation, whisper.cpp, and faster-whisper.

### **9.1 Faster-Whisper: The Efficiency Champion**

Our research indicates that faster-whisper is the superior choice for this Python-centric application.

* **Mechanism:** It uses CTranslate2, a custom C++ inference engine that implements aggressive optimizations like weights quantization, layer fusion, and batch reordering.  
* **Benchmark Data:**  
  * **Speed:** It is up to 4 times faster than openai/whisper for the same accuracy.  
  * **Memory:** By utilizing 8-bit quantization, it drastically reduces memory usage. The large-v2 model, which normally requires \~10GB VRAM, runs in \~3GB VRAM. This is crucial for users running the server on a gaming PC that is simultaneously rendering a 3D game or VTT.  
* **Streaming Support:** While whisper.cpp is faster on Apple Silicon (using Metal), faster-whisper provides better Python bindings and integration with the VAD and Diarization libraries needed for the rest of the pipeline.

### **9.2 The Importance of Voice Activity Detection (VAD)**

Processing silence is a major inefficiency in streaming transcription. A typical D\&D session may have 20-30% silence or non-speech audio (dice rolling, map checking).

* **Silero VAD:** Faster-Whisper integrates Silero VAD. This model has a Real-Time Factor (RTF) of 0.004 on a single CPU core, meaning it takes 4 milliseconds to process 1 second of audio.  
* **Optimization:** By pre-filtering audio with VAD, we prevent the heavy Transformer model from running on silence. This not only saves energy but improves the transcript quality by preventing the model from hallucinating text from background noise.

## **10\. Deep Dive: Streaming Diarization Architectures**

Diarization in a live environment is fundamentally different from offline processing.

### **10.1 The Diart Framework**

Diart is identified as the most capable open-source library for this task. It builds upon pyannote.audio but wraps it in a streaming architecture.

* **Sliding Window:** It processes audio in chunks (e.g., 500ms step).  
* **Latency:** The system inherently introduces latency (typically 2-4 seconds). This is because the embedding model needs enough audio context to reliably identify a speaker. Attempting to diarize 100ms chunks results in erratic label switching.  
* **Output:** The pipeline produces (start, end, speaker\_id) tuples. Crucially, Diart supports **incremental clustering**, meaning it remembers speakers from the start of the session and matches new speech to those established profiles.

### **10.2 The Overlap Problem**

D\&D sessions feature frequent overlapping speech. Standard models struggle here. pyannote.audio (and thus Diart) utilizes "overlap-aware" segmentation.

* **Powerset Encoding:** The segmentation model predicts a powerset of speakers (e.g., {Speaker 1, Speaker 2} speaking simultaneously).  
* **Impact:** While separating the audio signals for perfect transcription of both speakers is still computationally prohibitive for real-time consumer hardware, detecting the overlap allows the UI to flag the transcript segment, warning the user of potential errors.

## **11\. Frontend Implementation Details**

### **11.1 Audio Context Mixing**

The requirement to mix getUserMedia (Mic) and getDisplayMedia (System) is solved via the Web Audio API.

* **Gain Nodes:** These are essential. System audio is usually mastered loud (0dB). Microphones are dynamic and quieter (-12dB to \-20dB). Without mixing GainNodes to attenuate the system audio, the transcription model will fail to hear the user over the background music.

### **11.2 WebSocket Resilience**

WebSocket connections are fragile. The React frontend must implement a robust reconnection strategy.

* **Buffering:** When the socket closes unexpectedly, the MediaRecorder keeps producing Blobs. The app must store these in an array.  
* **Reconnection:** Upon re-establishing the socket, the app must sequentially upload the buffered blobs before resuming real-time streaming to ensure chronological integrity of the transcript.

## **12\. Final Recommendation**

For a developer building a D\&D transcription tool, the recommended stack is **Vite/React** for the frontend (leveraging AudioContext for mixing) and **Python/FastAPI** for the backend. The backend should utilize **Faster-Whisper** (with int8 quantization and VAD enabled) for transcription and **Diart** for diarization. This combination maximizes performance on consumer hardware, eliminates cloud costs, and provides the flexibility to handle the unique vocabulary and acoustic chaos of a tabletop role-playing game.

#### **Works cited**

1\. Choosing between Whisper variants: faster-whisper, insanely-fast-whisper, WhisperX | Modal Blog, https://modal.com/blog/choosing-whisper-variants 2\. MediaDevices: getDisplayMedia() method \- Web APIs | MDN, https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getDisplayMedia 3\. can be use getUserMedia and getDisplayMedia simultaneously \- Stack Overflow, https://stackoverflow.com/questions/62792024/can-be-use-getusermedia-and-getdisplaymedia-simultaneously 4\. How do you combine many audio tracks into one for mediaRecorder API? \- Stack Overflow, https://stackoverflow.com/questions/55165335/how-do-you-combine-many-audio-tracks-into-one-for-mediarecorder-api 5\. Mixing Audio elements into one stream destination for use with MediaRecorder, https://stackoverflow.com/questions/54114613/mixing-audio-elements-into-one-stream-destination-for-use-with-mediarecorder 6\. Screen and Webcam Mixing and Recording with Web APIs | Nearform, https://nearform.com/digital-community/screen-webcam-mixing-recording/ 7\. Creating Media in the Browser: Screen Capture, Audio Tools, and MediaRecorder Explained | by Hajagha Hasanli | Medium, https://medium.com/@hajaghahasanli/creating-media-in-the-browser-screen-capture-audio-tools-and-mediarecorder-explained-fe4e617f7efc 8\. Using the MediaStream Recording API \- MDN Web Docs, https://developer.mozilla.org/en-US/docs/Web/API/MediaStream\_Recording\_API/Using\_the\_MediaStream\_Recording\_API 9\. How to create a video and audio recorder in React \- LogRocket Blog, https://blog.logrocket.com/how-to-create-video-audio-recorder-react/ 10\. How to Build a Streaming Open-Source Whisper WebSocket Service | by David Richards, https://medium.com/@david.richards.tech/how-to-build-a-streaming-whisper-websocket-service-1528b96b1235 11\. Faster Whisper transcription with CTranslate2 \- GitHub, https://github.com/SYSTRAN/faster-whisper 12\. I compared the different open source whisper packages for long-form transcription \- Reddit, https://www.reddit.com/r/LocalLLaMA/comments/1brqwun/i\_compared\_the\_different\_open\_source\_whisper/ 13\. Silero VAD: pre-trained enterprise-grade Voice Activity Detector \- GitHub, https://github.com/snakers4/silero-vad 14\. Best Voice Activity Detection 2025: Cobra vs Silero vs WebRTC VAD \- Picovoice, https://picovoice.ai/blog/best-voice-activity-detection-vad-2025/ 15\. Diart: A Python Library for Real-Time Speaker Diarization \- Journal of Open Source Software, https://joss.theoj.org/papers/10.21105/joss.05266 16\. juanmc2005/diart: A python package to build AI-powered real-time audio applications \- GitHub, https://github.com/juanmc2005/diart 17\. pyannote/pyannote-audio: Neural building blocks for speaker diarization: speech activity detection, speaker change detection, overlapped speech detection, speaker embedding \- GitHub, https://github.com/pyannote/pyannote-audio 18\. pyannote/segmentation-3.0 \- Hugging Face, https://huggingface.co/pyannote/segmentation-3.0 19\. Audio Pre-Processings For Better Results in the Transcription Pipeline \- Medium, https://medium.com/@developerjo0517/audio-pre-processings-for-better-results-in-the-transcription-pipeline-bab1e8f63334 20\. pyannote/speaker-diarization \- Hugging Face, https://huggingface.co/pyannote/speaker-diarization 21\. Increasing speed of Speaker Diarization pipeline with CPU \#778 \- GitHub, https://github.com/pyannote/pyannote-audio/discussions/778 22\. StreamingSpeakerDiarization PyTorch Model \- Model Zoo, https://modelzoo.co/model/streamingspeakerdiarization 23\. Speaker Diarization of Known Speakers · pyannote pyannote-audio · Discussion \#1667, https://github.com/pyannote/pyannote-audio/discussions/1667 24\. Whisper Variants Comparison: What Are Their Features And How To Implement Them?, https://towardsai.net/p/machine-learning/whisper-variants-comparison-what-are-their-features-and-how-to-implement-them 25\. Systematic Evaluation of Online Speaker Diarization Systems Regarding their Latency, https://arxiv.org/html/2407.04293v1