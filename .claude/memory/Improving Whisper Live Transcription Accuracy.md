

# **Architectural Optimization of OpenAI Whisper for High-Fidelity Streaming Transcription: Strategies for Accuracy, Latency, and Formatting**

## **1\. Introduction and Problem Space Analysis**

The deployment of Large Language Models (LLMs) and Transformer-based architectures in real-time environments presents a fundamental engineering paradox: the tension between the model's requirement for extensive context to achieve high accuracy and the user's requirement for low latency to maintain conversational flow. This report provides a comprehensive architectural analysis and implementation guide for optimizing OpenAI’s Whisper model for live-streaming transcription. Specifically, it addresses the technical challenges associated with processing short audio segments, the degradation of sentence structure and formatting caused by naive Voice Activity Detection (VAD) cutoffs, and the rigorous implementation of overlapping processing strategies.

The user's current implementation—processing intermittent and final segments of up to 3 seconds controlled by VAD—represents a standard initial approach to streaming ASR (Automatic Speech Recognition) but suffers from pathological failure modes inherent to the Whisper architecture. Unlike traditional streaming models based on Recurrent Neural Network Transducers (RNN-T) or Connectionist Temporal Classification (CTC), which operate frame-synchronously and are acoustically local, Whisper is an encoder-decoder Transformer trained on sequence-to-sequence (Seq2Seq) objectives with a rigorous 30-second context window.1

When this architecture is forced to process isolated 3-second chunks, two distinct categories of error emerge. First, the **Acoustic Boundary Effect**: truncation of audio often occurs mid-phoneme. Without the subsequent acoustic frames, the encoder produces ambiguous feature vectors, forcing the decoder to hallucinate a token that fits the incomplete data, often leading to "slip-of-the-ear" errors where phonetically similar but semantically divergent words are chosen.3 Second, the **Semantic Context Vacuum**: Whisper relies on the surrounding text (both past and future within the window) to resolve homophones, determine punctuation, and establish capitalization. A 3-second segment often lacks the syntactic cues required to distinguish a question from a statement or to identify proper nouns, directly leading to the "messed up" sentence structures and formatting inconsistencies observed in the deployment.5

To resolve these issues while retaining the high accuracy of the Whisper model, this report proposes a transition from discrete chunking to a **Sliding Window with Local Agreement** architecture, potentially augmented by a **Dual-Stream (Hybrid) Processing** strategy. This document will exhaustively detail the theoretical underpinnings, algorithmic implementation, and performance optimizations required to build a production-grade streaming engine that rivals commercial solutions like Deepgram Nova-2 in stability while leveraging the open-source flexibility of Whisper.7

---

## **2\. Theoretical Constraints of Streaming Transformers**

To effectively engineer a solution, one must first understand the mechanical reasons why Whisper fails under short-segment conditions. The model's behavior is not random; it is a deterministic product of its training data and attention mechanisms.

### **2.1 The Sequence-to-Sequence Architecture Mismatch**

Whisper utilizes a standard Transformer encoder-decoder architecture. The encoder processes the Log-Mel spectrogram of the input audio, transforming it into a sequence of high-dimensional hidden states. The decoder then generates text tokens autoregressively, attending to the entire encoder output sequence at every step.1

This design is inherently **non-causal** regarding the input audio. In the encoder, the self-attention layers allow every acoustic frame to attend to every other frame within the 30-second window. This bidirectional context is what gives Whisper its robustness against noise and accents in offline processing. However, in a streaming scenario, the future context is unavailable.

* **The Zero-Padding Artifact:** Whisper models are trained almost exclusively on 30-second audio clips. If the input audio is shorter than 30 seconds, the inference pipeline pads the remainder with silence (zeros). When a 3-second chunk is fed into the model, 90% of the input is padding. This creates a massive distribution shift from the training data. The model "expects" a full sentence or paragraph. When confronted with a fragment and extensive silence, the attention heads often fail to focus correctly on the speech signal, leading to the decoder attending to the silence and generating hallucinations.10  
* **Autoregressive Instability:** The decoder predicts the next token based on the history of previously generated tokens. If the audio is cut mid-sentence (e.g., "The weather is..."), and the segment ends, the decoder is forced to predict an End-of-Text (EOT) token or continue generating based on probability. In short segments, the probability mass for completing the sentence with a hallucination often exceeds the probability of outputting a partial sentence, causing the model to fabricate endings that were never spoken.12

### **2.2 The Acoustic-Semantic Formatting Dependency**

The user specifically notes that "sentence structure or word choice gets messed up" depending on the VAD cutoff. This is a direct consequence of how Whisper handles formatting. Unlike older ASR systems that output raw text and use a separate Inverse Text Normalization (ITN) model for punctuation, Whisper predicts punctuation marks as tokens within the same autoregressive stream.

* **Prosodic and Syntactic Cues:** To decide whether to place a comma, a period, or a question mark, Whisper integrates both acoustic prosody (rising pitch at the end of a sentence) and syntactic structure (word order).  
* **The Latency of Formatting:** Consider the phrase: *"Call me Ishmael."* vs. *"Call me, Ishmael."* The acoustic difference might be a subtle pause or tonal shift. If the VAD cuts the audio immediately after "me," the model loses the timing information of the pause and the acoustic onset of "Ishmael." Consequently, it may output "Call me" (no punctuation) or "Call me." (incorrect period).  
* **Capitalization Dependency:** Similarly, capitalization is often determined by the preceding punctuation. If the previous segment ended without a period due to a premature cutoff, the next segment will likely start with a lowercase letter, cascading the formatting error throughout the transcript.5

### **2.3 Hallucination Loops and VAD Interaction**

A critical failure mode in streaming Whisper is the "hallucination loop," where the model repeats a phrase (e.g., "Thank you for watching" or "TBS") or generates incoherent text during periods of silence.

* **Mechanism:** When the encoder input is dominated by silence (low variance features), the cross-attention weights in the decoder become diffuse or latch onto specific "sink tokens" that trigger memorized patterns from the training set (which consists largely of internet video subtitles).  
* **VAD as a Double-Edged Sword:** The user employs VAD to control segment cutoffs. While VAD is essential to filter out silence, naive VAD implementation that chops audio tightly around speech often removes the "breath" before a sentence or the trailing fade-out. This removal creates "hard cuts" that sound unnatural to the model, mimicking the acoustic signature of broken audio or editing artifacts, which can confuse the decoder and lead to omitted words or lower confidence scores.14

---

## **3\. Strategy A: The Sliding Window & Local Agreement Architecture**

To address the requirement for "efficient strategies for overlapping processing," the industry-standard approach for adapting Whisper to real-time streams is the **Sliding Window with Local Agreement**. This method decouples the *inference window size* from the *update latency*, effectively simulating a continuous stream while adhering to Whisper's 30-second context requirement.

### **3.1 Buffer Topology and Sliding Logic**

Instead of processing discrete 3-second chunks as they arrive (the user's current method), the system must maintain a **Rolling Audio Buffer**.

**The Buffer Structure:**

* **Capacity:** The buffer holds a maximum of 30 seconds of audio, matching Whisper’s receptive field.16  
* **Ingestion:** New audio chunks (e.g., 0.5s or 1.0s) are appended to the end of the buffer.  
* **Inference Trigger:** A transcription request is triggered every $T$ seconds (the step size), where $T$ defines the latency. For example, triggering every 2 seconds means the user sees updates every 2 seconds, but the model processes the *last 30 seconds* of accumulated audio.

Advantage over Naive Chunking:  
By always passing the previous \~28 seconds of audio along with the new 2 seconds, the model has full historical context. It can see the beginning of the sentence while predicting the end. This drastically reduces the "messed up sentence structure" because the model is no longer blind to the grammatical subject or the acoustic start of the phrase.10

### **3.2 The Local Agreement Algorithm (Stability Heuristic)**

The primary challenge with sliding windows is **output instability**. Since the window shifts, the model re-transcribes the same audio multiple times. As new context arrives (the "future" for the older words), the model might change its prediction for a word it previously transcribed.

* *Example:*  
  * *Step 1 (Audio 0-5s):* "The weather is **create**" (Audio cut off at 'great')  
  * *Step 2 (Audio 0-7s):* "The weather is **great today**" (With more context, 'create' corrects to 'great')

If the system blindly emits the result of Step 1 to the user, the transcript will be wrong. If it waits for 30 seconds to confirm, latency is unacceptable. The **Local Agreement** policy solves this by determining which part of the transcript is "stable" enough to lock in.19

Algorithm Definition:  
Let $H\_n$ be the hypothesis (transcript) at step $n$.  
Let $H\_{n-1}$ be the hypothesis at step $n-1$.  
The system compares $H\_n$ and $H\_{n-1}$ to find the Longest Common Prefix (LCP).

1. **Alignment:** The tokens of both hypotheses are aligned.  
2. **Comparison:** The algorithm iterates from the start. As long as token $t\_i$ in $H\_n$ matches token $t\_i$ in $H\_{n-1}$, that token is considered "Stable."  
3. **Divergence Point:** The index $k$ where the tokens differ marks the "Unstable Frontier."  
4. **Commitment Policy (N-Block Agreement):** A stricter policy requires a token to match across $N$ consecutive windows (e.g., $N=2$ or $N=3$) before being committed.  
   * *Mechanism:* If "great" appears in Step 1, Step 2, and Step 3, it is highly likely to be correct. The system "commits" this word, sends it to the client as final, and removes the corresponding audio from the start of the buffer to prevent infinite growth.  
5. **Safety Margin:** It is crucial *never* to commit up to the very last matching token. The last 1-2 words of the LCP are often susceptible to change as the next word arrives (e.g., "New York" vs. "New York City"). A heuristic buffer of 1.0–2.0 seconds of "committed" text is kept in the processing window to provide context for the next inference.19

### **3.3 Overlap Processing Efficiency Strategies**

The user asks for "efficient strategies." Re-processing 30 seconds of audio every 2 seconds is computationally expensive (15x redundancy). Several optimizations exist:

1\. KV-Caching (Key-Value Cache):  
In standard LLM inference, the Key and Value matrices of the attention mechanism for previous tokens are cached so they don't need to be recomputed. However, standard Whisper implementations (like openai/whisper) do not natively support KV-caching across sliding windows because the positional embeddings change when the audio shifts (i.e., time $t=5s$ becomes $t=3s$ in the next window after trimming).

* **State-of-the-Art Workaround:** Specialized implementations like **Whisper-Streaming** or **WhisperKit** modify the encoder to accept a "prompt cache" or use a rolling buffer approach that maintains the encoder states for the overlapping section. This can reduce the encoder compute load by \~80%.22

2\. Prompt Passing (Context Carry-Over):  
Instead of relying solely on the audio overlap, the system extracts the text of the committed segments and feeds it into the initial\_prompt of the next inference call.

* *Mechanism:* transcribe(audio\_buffer, initial\_prompt="The weather is great today").  
* *Benefit:* This forces the model to respect the previous context, ensuring that the new prediction (e.g., ", and sunny") follows the grammatical and formatting style of the finalized text. This is the single most effective method for maintaining sentence structure across VAD cutoffs.24

### **3.4 Handling VAD Cutoffs within Sliding Windows**

The user's problem of "VAD controlled cutoffs" messing up structure implies the VAD is determining the *inference boundary*. In a sliding window, VAD should instead determine the *buffer composition*.

* **Soft VAD:** Do not stop recording when silence is detected. Instead, use VAD to tag regions of the buffer. If the end of the buffer is silence, do not trigger inference yet—wait until new speech frames arrive. This prevents the model from trying to transcribe a half-finished word at the end of a breath group.19

---

## **4\. Strategy B: The Dual-Stream "Hybrid" Architecture**

The user asks about "separate processes transcribing longer sections for a final pass." This architecture, often termed **Optimistic Concurrency Control** or **Dual-Stream Transcription**, is the gold standard for production systems (used by Otter.ai, Deepgram, etc.) to balance the conflicting demands of latency and accuracy.11

### **4.1 Architecture Overview**

This strategy runs two independent transcription processes in parallel, often on different hardware or with different model sizes.

#### **Stream 1: The "Fast Lane" (Real-Time / Tentative)**

* **Goal:** Instant visual feedback.  
* **Model:** tiny.en, base.en, or distil-whisper-small.  
* **Configuration:**  
  * **Window:** Short sliding window (e.g., 5-8 seconds).  
  * **Update Rate:** High frequency (every 200-500ms).  
  * **Decoding:** Greedy decoding (Beam Size \= 1\) for speed.  
  * **VAD:** Aggressive; minimal padding.  
* **Output:** Marked as **"Tentative"** or "Draft." In the UI, this text usually appears in gray or italics. It effectively says to the user: *"I heard something like this, but I'm checking."*

#### **Stream 2: The "Slow Lane" (Finalization / Truth)**

* **Goal:** Maximum accuracy, perfect punctuation, speaker diarization.  
* **Model:** large-v3, large-v3-turbo.  
* **Configuration:**  
  * **Window:** Long, VAD-segmented chunks (15-30 seconds).  
  * **Trigger:** Triggered asynchronously when a distinct sentence boundary or pause (\>1s) is detected by VAD, or when the buffer fills.  
  * **Decoding:** Beam Search (Beam Size \= 5), detailed temperature fallback, entropy thresholds.  
  * **Context:** Uses the full initial\_prompt from the previous finalized block.  
* **Output:** Marked as **"Final."** This text overwrites the tentative text.

### **4.2 Synchronization and Reconciliation Logic**

The core complexity of this strategy is merging the two streams on the client side without jarring "jumps" or repeated text. This requires a robust **Anchor Timestamp** system.

**Implementation Logic:**

1. **Global Clock:** Both streams must reference a single global clock (relative to the start of the stream).  
2. **Tentative Emission:** The Fast Lane emits events: {start: 10.5, end: 12.1, text: "I think so", status: "tentative"}.  
3. **Final Emission:** The Slow Lane emits events: {start: 0.0, end: 15.0, text: "Previous sentence. I think so.", status: "final"}.  
4. **Frontend Reconciliation (Diffing):**  
   * The frontend maintains a FinalizedPoint (timestamp).  
   * When a "Final" packet arrives with end=15.0, the FinalizedPoint advances to 15.0.  
   * Any "Tentative" text with a start \< 15.0 is discarded/hidden.  
   * Any "Tentative" text with start \> 15.0 is displayed after the final text.  
   * **Optimistic UI:** This pattern mimics the useOptimistic hook in React applications, where the UI assumes success (Fast Lane) and then reconciles with the server truth (Slow Lane).29

### **4.3 Why This Solves the User's Problem**

The user's issue is "messed up sentence structure" due to cutoffs.

* In the Dual-Stream approach, the **Slow Lane** never processes a cutoff. It waits until the VAD signals a safe pause (e.g., 500ms of silence).  
* Consequently, the Slow Lane always sees complete semantic units (sentences or clauses).  
* Whisper large-v3 running on a complete sentence has near-human performance in determining punctuation and structure.  
* The user sees the "messed up" version for only 1-2 seconds (Fast Lane) before it "snaps" into the correct, beautifully formatted version (Slow Lane). This perceived latency is acceptable for the trade-off in quality.18

---

## **5\. Voice Activity Detection (VAD): The Critical Control Layer**

The user mentions their current setup is "VAD controlled." However, standard VAD libraries often clip the critical onset and offset of speech, which confuses Whisper. A high-fidelity implementation requires **Silero VAD** with specific tuning.27

### **5.1 The Acoustic Boundary Problem**

Whisper is sensitive to "start tokens." If the VAD cuts the 'h' off "hello," Whisper hears "ello" and might transcribe "yellow" or "fellow." This error propagates because the internal state of the decoder is now conditioned on a wrong word.

### **5.2 Optimized VAD Configuration**

To support the "Separate Processes" strategy effectively, the VAD must be configured to be "generous" with audio padding.

| Parameter | Recommended Value | Implication for Whisper |
| :---- | :---- | :---- |
| **Model** | Silero VAD v4/v5 | Industry standard for speed/accuracy (1ms inference). |
| **Window Size** | 512 samples (32ms) | Granularity of detection. |
| **Speech Pad (Start)** | **300ms \- 500ms** | *Critical.* Adds audio *before* the trigger. Captures breath and initial consonants. Prevents "word choice" errors. |
| **Speech Pad (End)** | **500ms \- 1000ms** | *Critical.* Keeps audio after speech stops. Captures the prosodic fall (pitch drop), telling Whisper to add a period vs. a comma. |
| **Min Silence Duration** | 1000ms | Defines a "Final" segment. Only trigger the Slow Lane if silence \> 1s is detected. |

### **5.3 Silence Suppression to Prevent Hallucinations**

A major source of "messed up" output is Whisper processing silence.

* **Logic:** Before sending a chunk to the Fast Lane or Slow Lane, calculate the speech\_probability of the buffer using the VAD.  
* **Threshold:** If mean(speech\_prob) \< 0.3, **abort inference**. Do not send to Whisper.  
* **Outcome:** This eliminates the looping "Thanks for watching" or "TBS" hallucinations that occur when Whisper tries to decode background noise.13

---

## **6\. Advanced Context Management & Formatting**

The user asks about "final formatting." Whisper's native formatting is probabilistic. To guarantee professional results (e.g., AP Style capitalization, correct dollar signs), we must move beyond simple inference.

### **6.1 Recursive Prompt Engineering**

As described in Section 3.3, passing the previous text as initial\_prompt is vital. However, one must manage **Context Drift**.

* **The Repetition Hazard:** If the previous segment contained a repetition (e.g., "very very"), and this is passed in the prompt, Whisper is statistically likely to continue repeating.  
* **Sanitization:** The initial\_prompt must be sanitized.  
  * Remove text in brackets (e.g., \`\`, \[Music\]).  
  * Deduplicate consecutive identical words.  
  * Limit length to the last 224 tokens (Whisper's prompt limit).26

### **6.2 Post-Processing with Restoration Models**

For the "Final Pass" (Slow Lane), relying solely on Whisper for punctuation is risky for short sentences.

* **Solution:** Integrate a **Punctuation Restoration Model**.  
* **Architecture:** BERT-based models (e.g., felflare/bert-restore-punctuation or NVIDIA NeMo).  
* **Pipeline:**  
  1. Whisper Output (Raw): "using openai whisper models"  
  2. Punctuation Model: "Using OpenAI Whisper models."  
* **Performance:** These models are small (\~100MB) and fast (\<50ms). Running this on the output of the Slow Lane guarantees that every segment displayed to the user is grammatically structured, addressing the user's specific complaint about "sentence structure".32

### **6.3 Inverse Text Normalization (ITN)**

To ensure "twenty five" becomes "25" and "doctor smith" becomes "Dr. Smith," use ITN rules.

* **Tools:** whisper-normalizer (Python package based on OpenAI's internal rules) or NeMo ITN.  
* **Integration:** Apply ITN *after* Punctuation Restoration in the Slow Lane pipeline.2

---

## **7\. Comparative Analysis: Strategy Selection**

The following table compares the two proposed strategies against the user's current setup to facilitate a decision.

| Feature | Current Setup (Naive VAD Chunks) | Strategy A: Sliding Window (Recommended) | Strategy B: Dual-Stream (Hybrid) (Gold Standard) |
| :---- | :---- | :---- | :---- |
| **Logic** | Process isolated 3s files. | Process rolling 30s buffer every 2s. | Process continuous stream (Fast) \+ VAD-gated chunks (Slow). |
| **Context** | **Poor** (0-3s). | **Full** (30s). | **Full** (30s+). |
| **Latency** | Low (variable). | Medium (depends on step size). | **Instant** (Fast) / High (Slow). |
| **Accuracy** | **Low** (boundary errors). | **High** (contextual stability). | **Maximum** (optimal decoding). |
| **Structure** | "Messed up" (cutoffs). | Stable (Local Agreement). | **Perfect** (Restoration models). |
| **Complexity** | Low. | High (Buffer algorithm). | Very High (Sync logic). |
| **Cost** | Low. | Medium (Redundant inference). | High (2x Compute). |

**Implications for the User:**

* If the priority is **fixing sentence structure** with minimal architectural change, adopt **Strategy A (Sliding Window)**. The continuous context will resolve 90% of the cutoff issues.  
* If the priority is **broadcast-quality formatting** and user experience, adopt **Strategy B (Dual-Stream)**. This allows the system to hide the "messy" processing of the live stream behind a layer of tentative text, eventually replacing it with perfect, post-processed transcripts.

---

## **8\. Implementation Guide: The Unified VAD-Gated Sliding Window**

Given the constraints of typical deployments, the most "efficient strategy" that balances the user's needs is a hybrid implementation of Strategy A with the VAD gating of Strategy B.

### **8.1 Component Pipeline**

1. **Audio Ingestion:**  
   * Capture audio in 20ms frames.  
   * Pass to **Silero VAD**.  
2. **Buffer Controller:**  
   * **Rolling Buffer:** Stores last 30s of audio.  
   * **VAD Trigger:**  
     * If VAD detects speech start: Mark timestamp.  
     * If VAD detects silence \> 500ms: Mark "Potential Break."  
   * **Inference Timer:** Trigger Whisper every 2 seconds, OR immediately upon "Potential Break."  
3. **Inference Engine (Faster-Whisper):**  
   * Use faster-whisper (CTranslate2 backend) for 4x speedup.36  
   * **Quantization:** int8 on GPU.  
   * **Prompt:** last\_committed\_text\[-200 chars:\].  
4. **Local Agreement Logic:**  
   * Compare current transcript with previous.  
   * **Stability Rule:** Only commit words that are followed by at least 1 second of audio in the buffer (i.e., don't commit the word at the very edge).  
   * **Formatting Check:** If the committed segment does not end in punctuation, assume it is incomplete. Do not display it as a "block" in the UI; append it to the current stream.  
5. **Frontend Update:**  
   * Send {stable\_text, unstable\_text} to UI.  
   * UI renders stable\_text in Black, unstable\_text in Gray.

### **8.2 Handling "Messed Up" Word Choices**

The "Local Agreement" logic specifically targets the word choice issue. By forcing the system to wait until a word is "stable" (i.e., verified by subsequent audio context), the system effectively "predicts" the correct word retrospectively.

* *Scenario:* User says "The sea..." (cut). Model hears "see."  
* *Next Window:* User says "...is blue." Model hears "The sea is blue."  
* *Correction:* The "Local Agreement" sees that "see" changed to "sea" in the new context. It commits "sea." The user sees the text flip from "see" (gray) to "sea" (black). This self-correction is intrinsic to the overlapping strategy.4

---

## **9\. Conclusion**

The degradation of sentence structure and formatting in the user's current live-streaming tool is a deterministic result of starving the Whisper model of context. The VAD-controlled cutoffs at 3 seconds prevent the model from accessing the acoustic and semantic future needed to resolve ambiguities.

To rectify this, the system must move from a "file-based" mental model (transcribing chunks) to a "stream-based" mental model (rolling buffers). The most efficient strategy is the **Sliding Window with Local Agreement**, which artificially reconstructs the 30-second context window required by Whisper while delivering updates at low latency. For applications demanding the highest tier of formatting and stability, a **Dual-Stream Architecture**—employing a speculative fast model and a rigorous slow model—provides the best-in-class user experience, effectively decoupling the speed of display from the speed of accurate comprehension.

By integrating **Silero VAD** with padding (not just cutting), enforcing **Recursive Prompting**, and employing **Local Agreement** algorithms, the user can transform the current intermittent, error-prone output into a stable, professional-grade transcription stream.

#### **Works cited**

1. Adapting Whisper for Streaming Speech Recognition via Two-Pass Decoding \- ISCA Archive, accessed November 27, 2025, [https://www.isca-archive.org/interspeech\_2025/zhou25\_interspeech.pdf](https://www.isca-archive.org/interspeech_2025/zhou25_interspeech.pdf)  
2. Adapting Whisper for Streaming Speech Recognition via Two-Pass Decoding \- arXiv, accessed November 27, 2025, [https://arxiv.org/html/2506.12154v1](https://arxiv.org/html/2506.12154v1)  
3. \[2506.12154\] Adapting Whisper for Streaming Speech Recognition via Two-Pass Decoding, accessed November 27, 2025, [https://arxiv.org/abs/2506.12154](https://arxiv.org/abs/2506.12154)  
4. Simul-Whisper: Attention-Guided Streaming Whisper with Truncation Detection \- arXiv, accessed November 27, 2025, [https://arxiv.org/html/2406.10052v1](https://arxiv.org/html/2406.10052v1)  
5. Enhancing Whisper Transcripts: Punctuation & Capitalization \- Prospera Soft, accessed November 27, 2025, [https://prosperasoft.com/blog/openai/whisper-ai/whisper-punctuation-capitalization/](https://prosperasoft.com/blog/openai/whisper-ai/whisper-punctuation-capitalization/)  
6. (PDF) A light-weight and efficient punctuation and word casing prediction model for on-device streaming ASR \- ResearchGate, accessed November 27, 2025, [https://www.researchgate.net/publication/382364031\_A\_light-weight\_and\_efficient\_punctuation\_and\_word\_casing\_prediction\_model\_for\_on-device\_streaming\_ASR](https://www.researchgate.net/publication/382364031_A_light-weight_and_efficient_punctuation_and_word_casing_prediction_model_for_on-device_streaming_ASR)  
7. Whisper vs Deepgram 2025: Which Speech API Fits Your Stack?, accessed November 27, 2025, [https://deepgram.com/learn/whisper-vs-deepgram](https://deepgram.com/learn/whisper-vs-deepgram)  
8. Deepgram Nova 2 vs Whisper: 2025 Speech-to-Text Showdown \- BytePlus, accessed November 27, 2025, [https://www.byteplus.com/en/topic/409763](https://www.byteplus.com/en/topic/409763)  
9. Introducing Whisper \- OpenAI, accessed November 27, 2025, [https://openai.com/index/whisper/](https://openai.com/index/whisper/)  
10. Whisper Speech-to-Text Alternative for Real-time Transcription \- Picovoice, accessed November 27, 2025, [https://picovoice.ai/blog/whisper-speech-to-text-for-real-time-transcription/](https://picovoice.ai/blog/whisper-speech-to-text-for-real-time-transcription/)  
11. Need for Speed: How Transcribe Turbocharged Whisper for Real-Time Conversations, accessed November 27, 2025, [https://medium.com/dsaid-govtech/need-for-speed-how-transcribe-turbocharged-whisper-for-real-time-conversations-9325df6c9ec8](https://medium.com/dsaid-govtech/need-for-speed-how-transcribe-turbocharged-whisper-for-real-time-conversations-9325df6c9ec8)  
12. Whisper Models are Poisoned? · openai whisper · Discussion \#1783 \- GitHub, accessed November 27, 2025, [https://github.com/openai/whisper/discussions/1783](https://github.com/openai/whisper/discussions/1783)  
13. Investigation of Whisper ASR Hallucinations Induced by Non-Speech Audio This research was supported by the National Science Centre, Poland under Grant 2021/42/E/ST7/00452, the National Centre for Research and Development, Poland under Grant INFOSTRATEG-IV/0029/2022, and by program ”Excellence initiative – research university” \- arXiv, accessed November 27, 2025, [https://arxiv.org/html/2501.11378v1](https://arxiv.org/html/2501.11378v1)  
14. Solutions to Repeated Output Issues with Whisper \- Memo AI, accessed November 27, 2025, [https://memo.ac/blog/whisper-hallucinations](https://memo.ac/blog/whisper-hallucinations)  
15. How to avoid Hallucinations in Whisper transcriptions? \- OpenAI Developer Community, accessed November 27, 2025, [https://community.openai.com/t/how-to-avoid-hallucinations-in-whisper-transcriptions/125300?page=2](https://community.openai.com/t/how-to-avoid-hallucinations-in-whisper-transcriptions/125300?page=2)  
16. openai/whisper-large-v3 \- Hugging Face, accessed November 27, 2025, [https://huggingface.co/openai/whisper-large-v3](https://huggingface.co/openai/whisper-large-v3)  
17. Whisper Long-Form Transcription \- Medium, accessed November 27, 2025, [https://medium.com/@yoad/whisper-long-form-transcription-1924c94a9b86](https://medium.com/@yoad/whisper-long-form-transcription-1924c94a9b86)  
18. Can Whisper be used for real-time streaming ASR? \- YouTube, accessed November 27, 2025, [https://www.youtube.com/watch?v=\_spinzpEeFM](https://www.youtube.com/watch?v=_spinzpEeFM)  
19. ufal/whisper\_streaming: Whisper realtime streaming for long speech-to-text transcription and translation \- GitHub, accessed November 27, 2025, [https://github.com/ufal/whisper\_streaming](https://github.com/ufal/whisper_streaming)  
20. Turning Whisper into Real-Time Transcription System \- ACL Anthology, accessed November 27, 2025, [https://aclanthology.org/2023.ijcnlp-demo.3.pdf](https://aclanthology.org/2023.ijcnlp-demo.3.pdf)  
21. Exploring Whisper Model's Streaming ASR Capabilities | GoTranscript, accessed November 27, 2025, [https://gotranscript.com/public/exploring-whisper-models-streaming-asr-capabilities](https://gotranscript.com/public/exploring-whisper-models-streaming-asr-capabilities)  
22. Whisper (Whisper.cpp/WhisperKit) for live transcription \- why no prompt caching? : r/LocalLLaMA \- Reddit, accessed November 27, 2025, [https://www.reddit.com/r/LocalLLaMA/comments/1h2kvu2/whisper\_whispercppwhisperkit\_for\_live/](https://www.reddit.com/r/LocalLLaMA/comments/1h2kvu2/whisper_whispercppwhisperkit_for_live/)  
23. WhisperKit: On-device Real-time ASR with Billion-Scale Transformers \- arXiv, accessed November 27, 2025, [https://arxiv.org/html/2507.10860v1](https://arxiv.org/html/2507.10860v1)  
24. Whisper as an API is great, but having to send the whole payload upfront is a bu... | Hacker News, accessed November 27, 2025, [https://news.ycombinator.com/item?id=34986238](https://news.ycombinator.com/item?id=34986238)  
25. "initial\_prompt" appears to progressively override audio for longer streams · Issue \#278 · collabora/WhisperLive \- GitHub, accessed November 27, 2025, [https://github.com/collabora/WhisperLive/issues/278](https://github.com/collabora/WhisperLive/issues/278)  
26. Whisper prompting guide | OpenAI Cookbook, accessed November 27, 2025, [https://cookbook.openai.com/examples/whisper\_prompting\_guide](https://cookbook.openai.com/examples/whisper_prompting_guide)  
27. Silero VAD: pre-trained enterprise-grade Voice Activity Detector \- GitHub, accessed November 27, 2025, [https://github.com/snakers4/silero-vad](https://github.com/snakers4/silero-vad)  
28. Stops working after long gap with no speech? · openai whisper · Discussion \#29 \- GitHub, accessed November 27, 2025, [https://github.com/openai/whisper/discussions/29](https://github.com/openai/whisper/discussions/29)  
29. 5 Essentials for Modern Frontend Architecture | by Ashan Fernando | Bits and Pieces, accessed November 27, 2025, [https://blog.bitsrc.io/5-essentials-for-modern-frontend-architecture-e3342241cb15](https://blog.bitsrc.io/5-essentials-for-modern-frontend-architecture-e3342241cb15)  
30. useOptimistic \- React, accessed November 27, 2025, [https://react.dev/reference/react/useOptimistic](https://react.dev/reference/react/useOptimistic)  
31. Prompt Engineering in Whisper. Whisper, an AI model for speech… | by David Cochard | ailia Tech BLOG (EN) | Medium, accessed November 27, 2025, [https://medium.com/axinc-ai/prompt-engineering-in-whisper-6bb18003562d](https://medium.com/axinc-ai/prompt-engineering-in-whisper-6bb18003562d)  
32. punctuation-restoration · GitHub Topics, accessed November 27, 2025, [https://github.com/topics/punctuation-restoration?l=python\&o=desc\&s=forks](https://github.com/topics/punctuation-restoration?l=python&o=desc&s=forks)  
33. felflare/bert-restore-punctuation \- Hugging Face, accessed November 27, 2025, [https://huggingface.co/felflare/bert-restore-punctuation](https://huggingface.co/felflare/bert-restore-punctuation)  
34. Punctuation and Capitalization Model — NVIDIA NeMo Framework User Guide, accessed November 27, 2025, [https://docs.nvidia.com/nemo-framework/user-guide/24.12/nemotoolkit/nlp/punctuation\_and\_capitalization.html](https://docs.nvidia.com/nemo-framework/user-guide/24.12/nemotoolkit/nlp/punctuation_and_capitalization.html)  
35. From Conversational Speech to Readable Text: Post-Processing Noisy Transcripts in a Low-Resource Setting \- ACL Anthology, accessed November 27, 2025, [https://aclanthology.org/2025.wnut-1.15.pdf](https://aclanthology.org/2025.wnut-1.15.pdf)  
36. Faster Whisper transcription with CTranslate2 \- GitHub, accessed November 27, 2025, [https://github.com/SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)