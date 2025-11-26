# **Synchronous Textual Synthesis: A Master Architecture for Real-Time Transcription Interfaces**

## **Executive Summary**

The translation of human speech into digital text is a cornerstone of modern information accessibility, yet the transition from asynchronous, batch-processed transcription to real-time, low-latency streaming presents a formidable convergence of engineering and design challenges. As automatic speech recognition (ASR) engines evolve from simple phonetic matchers to complex large language models (LLMs) capable of contextual understanding, the user interface (UI) must bridge the gap between the probabilistic, fluctuating nature of machine inference and the human desire for stability, accuracy, and narrative flow.  
This report provides an exhaustive analysis of the user experience (UX) patterns and technical architectures required to build state-of-the-art live transcription tools. Specifically, it addresses the critical "overlap problem"—a phenomenon where the chunked nature of streaming audio processing results in duplicate words or phrases (e.g., "the quick brown fox fox jumps") that disrupt reading comprehension and erode user trust. By synthesizing data from ASR methodologies, sequence alignment algorithms, and cognitive load theory, this document defines a robust development guide. It proposes a "Stabilized Rolling Buffer" architecture that utilizes fuzzy logic and dynamic programming—specifically adaptations of the Needleman-Wunsch and Smith-Waterman algorithms—to seamlessly stitch disparate audio chunks into a coherent, flowing narrative.  
Furthermore, this report moves beyond mere text rendering to explore the "Typewriter Effect" and other visual heuristics that mask system latency, ensuring that the interface feels responsive and organic. It details the construction of user stories for diverse personas, from the passive caption consumer to the active medical scribe, and translates these needs into concrete frontend logic. The following analysis serves as a definitive blueprint for product architects and full-stack engineers tasked with delivering professional-grade real-time transcription services.

## **1\. The Cognitive Ergonomics of Real-Time Text**

The design of a real-time transcription interface is not merely a task of displaying data; it is an exercise in managing cognitive load. Unlike static text, which waits for the reader, streaming text is an active agent that demands attention. The user must parse incoming information while simultaneously integrating it with the previous context, often while listening to the audio source. This dual-modality processing creates a fragile cognitive environment where visual artifacts—such as flicker, jitter, and duplication—can catastrophically break concentration.

### **1.1 The User Persona and the Demand for Continuity**

To architect a solution, we must first deeply understand the user. While the technical implementation of ASR is generic, the consumption models vary significantly. Research identifies three primary personas whose distinct needs drive the feature set of the transcription interface.

#### **1.1.1 The Passive Consumer (Accessibility and Comprehension)**

This persona includes individuals who are Deaf or Hard of Hearing (DHH), as well as users in sound-sensitive environments who rely on captions to consume video content. For this group, the transcription is the primary source of information.

* **Critical Need:** Accuracy and Readability.  
* **Tolerance Profile:** They have a high tolerance for slight latency (up to 3-5 seconds) if it guarantees a stable, error-free stream. They have zero tolerance for "jitter" (text changing after it appears) or duplication, as these artifacts confuse the grammatical structure of the sentence, making comprehension nearly impossible.  
* **Visual Requirement:** High contrast, clear typography, and a "stickiness" to the bottom of the feed to prevent the need for manual scrolling.

#### **1.1.2 The Active Scribe (Meeting and Medical Documentation)**

This persona represents professionals—doctors, legal clerks, project managers—who use the tool to generate a record of a live conversation. They are often listening and reading simultaneously to verify details.

* **Critical Need:** Synchronization and Verifiability.  
* **Tolerance Profile:** They require low latency to match the text to the audio they are hearing. If the text lags by 10 seconds, the mental link between the spoken word and the written record is severed. They are highly sensitive to "hallucinations" (the AI inventing text during silence) and require visual indicators of confidence.  
* **Visual Requirement:** The ability to pause the auto-scroll to select and copy text while the transcription continues to buffer in the background.

#### **1.1.3 The Editor (Post-Event Correction)**

While this report focuses on real-time, the "Editor" persona often begins their work while the stream is still active, correcting errors on the fly.

* **Critical Need:** text stability.  
* **Tolerance Profile:** They cannot edit a moving target. If the text continually re-flows or updates past phrases (a phenomenon known as "retroactive correction"), their cursor position will jump, leading to immense frustration.  
* **Visual Requirement:** A clear demarcation between "Finalized" text (immutable) and "Interim" text (mutable).

### **1.2 Defining the "Overlap" User Story**

The central technical challenge addressed in this report—duplicate words at chunk boundaries—can be framed as a specific failure of the user story regarding "seamlessness." When an ASR system processes audio in overlapping windows to preserve context, it often outputs the same word at the end of Window A and the beginning of Window B. If the UI naively appends these strings, the result is stuttering text: "We need to move forward forward with the plan."  
**User Story:**  
*As a user relying on live transcription for comprehension, I require the text stream to flow as a continuous, grammatically correct narrative without repeating words or phrases at processing intervals, so that I can read at a natural pace without mentally editing the stream.*  
**Acceptance Criteria:**

1. **Deduplication:** The system must identify and merge overlapping text segments even when they differ slightly in punctuation or capitalization (e.g., merging "the end." with "the end is").  
2. **Latency Masking:** The merging process must occur within the single-frame rendering budget (approx. 16ms) to avoid freezing the UI.  
3. **Visual Stability:** The text must not "flash" the duplicate before removing it. The deduplication must happen in the data layer before the render layer.  
4. **Confidence Signaling:** The interface should visually distinguish between "tentative" text (which might be deduplicated or changed) and "committed" text (which is safe to read).

### **1.3 The Psychology of Text Stability**

The "flicker" effect—where text appears, changes, and settles—is a major source of user fatigue. Research indicates that users prefer a slightly delayed but stable transcript over a real-time but jittery one. The "Interim Results" provided by APIs like the Web Speech API or Google Cloud Speech-to-Text are volatile; the ASR model is constantly re-evaluating the hypothesis as more audio context arrives.  
If a user reads the word "The," and 100ms later it changes to "They," and 100ms later to "Their," the eye must perform multiple saccades (rapid movements) to scan the same position. This increases the "saccadic load." To mitigate this, a robust UI pattern involves a **Stabilization Buffer**: holding back the display of the most recent 500-1000ms of results until the confidence score stabilizes or the segment is finalized. This introduces a "Perceptual Latency," but significantly improves "Perceptual Quality."  
The following table summarizes the trade-offs in UI responsiveness strategies:

| Strategy | Mechanism | Pros | Cons | Target Persona |
| :---- | :---- | :---- | :---- | :---- |
| **Instant Stream** | Render every interim event immediately. | Lowest theoretical latency; feels "live." | High jitter/flicker; frequent reading errors; high cognitive load. | Active Scribe (who needs to see *something* happening). |
| **Buffered Finality** | Only render isFinal segments. | Zero jitter; perfect stability; easier to read. | High latency (sentence-based); feels disconnected from audio. | Passive Consumer (Post-event or delayed). |
| **Stabilized Hybrid** | Render final in black, buffered interim in grey. | Balances speed and stability; sets expectations via color. | Complex implementation; requires deduplication logic. | **Gold Standard** for general use. |

## **2\. The Architecture of Streaming Audio and Text**

To understand why words overlap and duplicate, one must look below the UI layer into the mechanics of streaming ASR. The "duplicate leading/trailing words" issue is an artifact of the **Chunking Strategy** used to process continuous audio data.

### **2.1 The Physics of Chunking**

Audio is a continuous waveform, but computers process discrete data. To transcribe a live stream, the client (browser or app) must capture a buffer of audio—typically 1 to 10 seconds—and send it to the ASR inference engine.  
If the system sends non-overlapping chunks (0-5s, 5-10s, 10-15s), a word spoken exactly at the 5-second mark might be split in half. The first chunk contains "hel-", the second contains "-lo". The ASR engine, lacking context for either half, will fail to recognize the word "hello."  
To solve this, developers implement **Sliding Windows** with overlap:

* **Chunk 1:** 0.0s to 5.0s  
* **Chunk 2:** 3.0s to 8.0s (2-second overlap)  
* **Chunk 3:** 6.0s to 11.0s (2-second overlap)

In this architecture, the audio from 3.0s to 5.0s is sent to the ASR engine *twice*. Consequently, the ASR engine transcribes it twice.

* **Transcript 1:** "Welcome to the **annual general meeting**"  
* **Transcript 2:** "**annual general meeting** let us begin"

The UI receives two strings:

1. "Welcome to the annual general meeting"  
2. "annual general meeting let us begin"

If the frontend simply concatenates these strings, the user sees:  
*"Welcome to the annual general meeting annual general meeting let us begin"*  
This redundancy is the root cause of the "duplicate words" complaint found in user forums for tools like Otter.ai and Google Voice Typing.

### **2.2 ASR Engine Behaviors: The Variable in the Equation**

Different ASR providers handle this internal buffering differently, which dictates the client-side logic required.

* **OpenAI Whisper (API & Local):** Whisper is a sequence-to-sequence model designed for block processing (usually 30s). It is not inherently streaming. When used in a streaming context (e.g., via whisper\_streaming or Vercel AI SDK), the client must manage the context window manually. Whisper is prone to "hallucinating" in silence, repeating the last token if the audio buffer contains only background noise.  
* **Google Speech-to-Text / Web Speech API:** These services provide interimResults and isFinal flags. The interim results are unstable hypotheses. The isFinal result is committed. However, the isFinal result of Chunk N and the isFinal result of Chunk N+1 can still overlap if the audio piping is not perfectly synchronized with the ASR's internal state.  
* **Deepgram / AssemblyAI (WebSocket Native):** These services are optimized for streaming. They often handle some deduplication server-side but still recommend a client-side buffer to smooth out network jitter and punctuation updates.

### **2.3 Network Jitter and Order of Delivery**

In a real-time web application, data packets do not always arrive in order. If the user is on a cellular connection, the WebSocket message for "Chunk 3" might arrive before "Chunk 2." If the UI renders Chunk 3 immediately, then receives Chunk 2 and appends it, the transcript becomes scrambled:  
*"let us begin... annual general meeting"*  
Therefore, a robust development guide must mandate a **Sequence Reordering Buffer**. Each transcript segment must carry a timestamp or a sequence ID. The UI should insert the segment into the correct position in the TranscriptStore rather than blindly appending it to the bottom.

### **2.4 The Problem of Punctuation and Capitalization**

A subtle but pervasive issue in deduplication is formatting.

* **Chunk 1:** "...end of the **sentence**" (No punctuation yet)  
* **Chunk 2:** "**Sentence.** And the next..." (Capitalized and punctuated)

A naive string match (string1.endsWith(string2)) will fail because "sentence" \\neq "Sentence.". The deduplication algorithm must be **normalization-aware**, stripping case and punctuation before comparing, while preserving the formatting of the *newest* (most accurate) chunk.

## **3\. Algorithmic Solutions: The "Stitching" Logic**

To merge overlapping chunks seamlessly, we must employ string alignment algorithms. While simple methods exist, professional-grade transcription requires techniques borrowed from bioinformatics (DNA sequencing) and fuzzy search.

### **3.1 Naive Approach: The Suffix-Prefix Overlay**

The most basic method is checking for exact string overlaps.  
**Logic:** Iterate from the longest possible overlap (e.g., length of the shorter string) down to a minimum threshold (e.g., 3 characters). Check if Tail(String A) equals Head(String B).  
`// Naive implementation`  
`function mergeStrings(a, b) {`  
    `for (let i = Math.min(a.length, b.length); i > 0; i--) {`  
        `if (a.endsWith(b.substring(0, i))) {`  
            `return a + b.substring(i);`  
        `}`  
    `}`  
    `return a + b;`  
`}`

**Failure Mode:** This approach fails catastrophically with ASR data. ASR is non-deterministic.

* String A: "The grey color"  
* String B: "The gray color is nice" Because "grey" \\neq "gray", the naive merge finds no overlap and outputs: "The grey color The gray color is nice.".

### **3.2 Fuzzy Logic: The Levenshtein Distance**

To handle "grey" vs "gray", we introduce **Fuzzy Matching**. The Levenshtein distance measures the number of single-character edits (insertions, deletions, substitutions) required to change one word into another.  
**Logic:** Instead of checking a \== b, we check Levenshtein(a, b) / max\_len \< Threshold. A threshold of 0.2 (20% difference) typically accounts for spelling variations and minor ASR flubs.  
However, calculating Levenshtein on long strings is computationally expensive (O(N \\times M)). In a high-frequency render loop (60fps), this can cause frame drops. We must optimize by tokenizing the strings (comparing words, not characters) and only checking the boundaries.

### **3.3 The Gold Standard: Needleman-Wunsch and Smith-Waterman**

For complex scenarios where the overlap might contain an extra word or a missing word (e.g., "the big red dog" vs "the red dog"), we turn to **Dynamic Programming**.

#### **3.3.1 Needleman-Wunsch (Global Alignment)**

This algorithm aligns two sequences from end-to-end. It constructs a matrix where every cell (i, j) represents the "score" of aligning the first i tokens of String A with the first j tokens of String B.  
**Scoring Model:**

* **Match:** \+1 (Words are identical or fuzzy-similar).  
* **Mismatch:** \-1 (Words are different).  
* **Gap:** \-2 (Skipping a word).

By tracing the path with the highest score through the matrix, the algorithm identifies exactly which words in the "Head" of String B correspond to the "Tail" of String A, even if there are errors.

#### **3.3.2 Smith-Waterman (Local Alignment)**

While Needleman-Wunsch looks for a total match, Smith-Waterman looks for the best *local* match. This is often superior for transcription because the "overlap" is just a small region at the boundary. Smith-Waterman sets negative scores to zero, effectively restarting the alignment search whenever a mismatch chain becomes too long. This allows it to find "islands" of matching text amidst noise.  
**Comparison of Algorithms:**

| Algorithm | Complexity | Best Use Case | Pros | Cons |
| :---- | :---- | :---- | :---- | :---- |
| **Naive Suffix** | O(N) | Simple, distinct text. | Extremely fast. | Fails on any minor difference (typo, punctuation). |
| **Levenshtein** | O(N \\times M) | Short, single-word errors. | Handles spelling variations. | Does not handle inserted/deleted words well ("gap" problem). |
| **Needleman-Wunsch** | O(N \\times M) | Full sentence alignment. | Handles gaps and insertions robustly. | Slower; assumes global relationship. |
| **Smith-Waterman** | O(N \\times M) | **Streaming Overlaps.** | Finds best sub-region match; highly robust. | Computationally intensive; overkill for perfect text. |
| **Diff-Match-Patch** | Optimized | **Production Web Apps.** | Industry standard (Google); optimized for text. | Requires external library. |

### **3.4 Implementation Guide: The "Anchor" Heuristic**

For a JavaScript-based web implementation, running full Smith-Waterman on every WebSocket message is often unnecessary. A hybrid approach—the **Anchor Heuristic**—offers the best balance of performance and accuracy.

1. **Tokenize:** Split strings into word arrays.  
2. **Anchor Search:** Look for the last 3 words of the Confirmed text in the first 10 words of the Incoming text.  
3. **Validation:** If a match is found, verify the context (one word before, one word after).  
4. **Fuzzy Fallback:** If no exact anchor is found, fall back to diff-match-patch (a library implementing Myers' diff algorithm) to perform a more expensive fuzzy check.

## **4\. Frontend Engineering and State Management**

A "User Story" is only as good as its code. This section translates the algorithmic theory into a concrete development guide for a React/Vue application.

### **4.1 The State Machine: Confirmed vs. Interim**

Never store the transcript as a single string. This makes deduplication impossible and React re-rendering painfully slow. Use a structured state object.  
`type TranscriptSegment = {`  
  `id: string;        // Unique UUID`  
  `text: string;      // The content`  
  `isFinal: boolean;  // True = Server committed; False = Hypothesis`  
  `timestamp: number; // For sorting`  
`};`

`type TranscriptState = {`  
  `confirmedSegments: TranscriptSegment; // The "Black" text`  
  `interimSegment: TranscriptSegment | null; // The "Grey" text`  
`};`

**Why separate them?** The confirmedSegments array is append-only (mostly). The interimSegment is volatile—it is replaced entirely 10-20 times per second. By separating them, you can use React.memo to prevent the confirmedSegments (which might be 10,000 words long) from re-rendering every time the user speaks a new syllable.

### **4.2 The Deduplication Pipeline (The "Brain")**

The core logic resides in the useEffect or WebSocket handler.  
**Step 1: Normalization** When a new chunk arrives, strip punctuation and lowercase it for comparison purposes only. Keep the original for display.  
**Step 2: Overlap Detection**

* **Scenario A (Interim Update):** The user is still speaking. The new interim chunk overlaps with the *previous* interim chunk.  
  * *Action:* Replace the previous interim entirely. The server's latest hypothesis is always authoritative over a stale hypothesis.  
* **Scenario B (Finalization):** The server sends a isFinal: true chunk.  
  * *Action:* Check for overlap against the *last* segment in confirmedSegments.  
  * *Algorithm:* Use diff-match-patch. Find the "Equal" nodes at the boundary. Trim the overlap from the *new* chunk (preserve the old confirmed text to avoid shifting layout). Append to confirmedSegments. Clear interimSegment.

### **4.3 Handling "Hallucinations" and Silence**

A major issue in UX is the "Silence Loop." If the user stops speaking, the WebSocket might keep sending the last known buffer. **Development Rule:** Implement a **Silence Gate**.

* If the ASR confidence score drops below 0.6, or if the VAD (Voice Activity Detection) signal is false, discard the interim result.  
* Do not render distinct duplicate phrases (e.g., "Thank you. Thank you.") unless they are separated by a significant time delta (\> 2 seconds), implying deliberate repetition.

### **4.4 Managing Visual Jitter (Debouncing)**

The server might send updates every 50ms. Rendering at 20fps is unnecessary for text and causes eye strain. **Pattern:** **Render Throttling.**

* Buffer incoming WebSocket messages in a standard JavaScript array (outside React state).  
* Use requestAnimationFrame or a setInterval (e.g., every 100ms) to flush the buffer to React state.  
* This creates a "micro-batching" effect that feels smoother and less "nervous" than raw streaming.

\#\# 5\. UI/UX Design Patterns for Fluidity  
Once the data is clean, the presentation layer must sell the illusion of a human typist.

### **5.1 The Typewriter Effect**

Simply appending a block of text feels robotic. The "Typewriter Effect" reveals characters one by one.

* **Implementation:** Use a library like TypeIt or framer-motion.  
* **The "Catch-Up" Algorithm:** You cannot type at a fixed speed (e.g., 50ms/char) because the speaker might talk faster than that. The buffer will grow infinitely, and the text will lag minutes behind.  
  * **Logic:** TypingSpeed \= Clamp(MinSpeed, MaxSpeed, BufferLength \* Factor).  
  * As the buffer (interimText.length) grows, the typing speed increases. If the speaker pauses, the typing slows down to a gentle finish. This dynamic pacing is critical for maintaining the "Live" feel while masking latency.

### **5.2 Confidence Coloring and "The Grey Zone"**

To manage the user's trust, we must be transparent about the data's reliability.

* **Visual Pattern:**  
  * **Final Text:** \#000000 (Black) or \#FFFFFF (White). High contrast.  
  * **Interim Text:** \#666666 (Grey). Lower contrast, signaling "subject to change."  
  * **The Cursor:** A blinking block ▋ or pipe | at the end of the interim text mimics a word processor, subconsciously suggesting "work in progress".

### **5.3 Auto-Scroll vs. User Control**

The "Auto-Scroll" behavior is the most common source of UX friction. **The "Sticky Bottom" Logic:**

* **Default:** The container stays pinned to the bottom. scrollTop \= scrollHeight.  
* **Interrupt:** If the user manually scrolls up (detect wheel or touchmove events), **disengage** the sticky lock.  
* **Indication:** Show a "Resume Scrolling ⬇" button floating over the content.  
* **Resumption:** Clicking the button or scrolling back to the bottom re-engages the lock.  
* **Crucial Detail:** When a new line is added while the user is scrolled up, do *not* jump the scroll position. The content height grows, but the viewport must remain stable on the text the user is reading.

## **6\. Testing, Quality Assurance, and Latency Metrics**

A development guide is incomplete without a testing strategy.

### **6.1 Measuring Latency**

Distinguish between **Network Latency** (Time from mic to socket message) and **Glass-to-Glass Latency** (Time from mic to pixel change).

* **Target:** \< 500ms for "Conversational" feel. \< 2s for "Captioning" feel.  
* **Measurement:** Encode a timestamp in the audio metadata or use a "clapperboard" audio spike and measure the time until the corresponding text appears on screen.

### **6.2 Chaos Testing for Overlaps**

Do not test only with clear speech. Test with:

1. **Fast Talkers:** High token-per-second rate.  
2. **Interruptions:** Two speakers talking over each other (diarization overlap).  
3. **Repetitive Speech:** "No no no no wait." (Tests the deduplication logic's ability to distinguish valid vs. error repetition).

### **6.3 Accessibility Compliance (WCAG)**

* **Guideline 1.2 (Time-based Media):** Captions must be synchronized.  
* **Font Size:** Allow user resizing without breaking the "sticky" scroll logic.  
* **Contrast:** Ensure the "Grey" interim text still meets the AA 4.5:1 contrast ratio against the background, or allow users to disable the distinct styling.

## **7\. Conclusion**

The creation of a seamless real-time transcription interface is a multidisciplinary feat. It requires the backend precision of a bioinformatics alignment algorithm, the frontend performance optimization of a gaming engine, and the visual sensitivity of a typographic design tool.  
By adopting the **Stabilized Rolling Buffer** architecture—where text is ingested into a volatile state, fuzzily aligned to remove artifacts, and then rhythmically rendered to the screen—developers can solve the "overlap problem" definitively. This approach transforms the jagged, stuttering output of raw ASR into a smooth, flowing narrative that respects the user's cognitive load and establishes trust in the automated record. The future of transcription is not just accurate; it is fluid, stable, and indistinguishable from the work of a human scribe.

#### **Works cited**

1\. Captioning \- Harvard University Disability Resources, https://accessibility.harvard.edu/captioning 2\. Captions/Subtitles | Web Accessibility Initiative (WAI) \- W3C, https://www.w3.org/WAI/media/av/captions/ 3\. Modeling and Improving Text Stability in Live Captions \- Alex Olwal, https://www.olwal.com/projects/research/text\_stability/liu\_text\_stability\_chi\_2023.pdf 4\. Live streaming closed captioning woes. Any help / tips greatly appreciated. \- Reddit, https://www.reddit.com/r/VIDEOENGINEERING/comments/gnbskz/live\_streaming\_closed\_captioning\_woes\_any\_help/ 5\. Transcribe StreamingClient \- AWS SDK for JavaScript v3, https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/client/transcribe-streaming 6\. Transcribing streaming audio \- AWS Documentation, https://docs.aws.amazon.com/transcribe/latest/dg/streaming.html 7\. Designing a natural and useful voice interface \- Wispr Flow, https://wisprflow.ai/post/designing-a-natural-and-useful-voice-interface 8\. The Complete Guide to Low-Latency Media Streaming for Developers, https://frejun.ai/low-latency-media-streaming-voice-structur/ 9\. Live Speech-to-Text Transcription Implementation | by Ryan Zheng | Medium, https://ryan-zheng.medium.com/live-speech-to-text-transcription-system-implementation-980b5dfe581f 10\. SpeechRecognition: interimResults property \- Web APIs | MDN, https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/interimResults 11\. Voice driven web apps \- Introduction to the Web Speech API | Blog ..., https://developer.chrome.com/blog/voice-driven-web-apps-introduction-to-the-web-speech-api 12\. Comparing the top low-latency video streaming protocols | Evercast Blog, https://www.evercast.us/blog/low-latency-video-streaming-protocols 13\. Modeling and improving text stability in live captions \- Google Research, https://research.google/blog/modeling-and-improving-text-stability-in-live-captions/ 14\. Implementing Real-Time Transcription: A Guide to Live Audio Transcription and Realtime Speech to Text \- VideoSDK, https://www.videosdk.live/developer-hub/social/implementing-real-time-transcription-guide 15\. Streaming and partial results \- Amazon Transcribe \- AWS Documentation, https://docs.aws.amazon.com/transcribe/latest/dg/streaming-partial-results.html 16\. Speech-to-Text Automatic Punctuation for Real-World Accuracy and Scale \- Deepgram, https://deepgram.com/learn/speech-to-text-automatic-punctuation-guide 17\. Creating streaming-like speech recognition with Whisper API chunks \- OpenAI, https://community.latenode.com/t/creating-streaming-like-speech-recognition-with-whisper-api-chunks/33912 18\. Otter.ai Pros and Cons | User Likes & Dislikes \- G2, https://www.g2.com/products/otter-ai/reviews?page=5\&qs=pros-and-cons 19\. My Otter.ai review: is it really the best transcription and note-taking tool? \- Techpoint Africa, https://techpoint.africa/guide/otter-ai-review/ 20\. Issue with Duplicate words and phrases using voice to text \- Samsung Community, https://us.community.samsung.com/t5/Galaxy-S-Phones/Issue-with-Duplicate-words-and-phrases-using-voice-to-text/td-p/1908806 21\. ufal/whisper\_streaming: Whisper realtime streaming for ... \- GitHub, https://github.com/ufal/whisper\_streaming 22\. Building Transcription and Entity Recognition Apps Using NVIDIA Riva, https://developer.nvidia.com/blog/building-transcription-and-entity-recognition-apps-using-riva/ 23\. Real-Time Audio Transcription API: How to Turn Speech to Text During Live Conferencing, https://blog.swmansion.com/real-time-audio-transcription-api-how-to-turn-speech-to-text-during-live-conferencing-f77e2ff3f4de 24\. Spark Stateful Stream Deduplication \- Rahul Sahoo \- Medium, https://lilmonk.medium.com/spark-stateful-stream-deduplication-5252e040e98f 25\. How to Deduplicate Events in Batch and Stream Processing Using Primary Keys | Upsolver, https://www.upsolver.com/blog/how-to-deduplicate-events-in-batch-and-stream-processing-using-primary-keys 26\. Online Punctuation Restoration using ELECTRA Model for streaming ASR Systems, https://www.isca-archive.org/interspeech\_2023/polacek23\_interspeech.html 27\. \[2306.01296\] Improved Training for End-to-End Streaming Automatic Speech Recognition Model with Punctuation \- arXiv, https://arxiv.org/abs/2306.01296 28\. Merging two strings with Suffix and Prefix using Python \- Tutorials Point, https://www.tutorialspoint.com/merging-two-strings-with-suffix-and-prefix-using-python 29\. Efficient Algorithm for String Concatenation with Overlap \- Stack Overflow, https://stackoverflow.com/questions/1285434/efficient-algorithm-for-string-concatenation-with-overlap 30\. Fuzzy String Matching – A Hands-on Guide \- Analytics Vidhya, https://www.analyticsvidhya.com/blog/2021/07/fuzzy-string-matching-a-hands-on-guide/ 31\. Fuzzy Search: How Google Understands Your Misspellings | by Rohan Jha | Medium, https://medium.com/@rohankjha.dev/fuzzy-search-how-google-understands-your-misspellings-5afd82952c1d 32\. Fuzzy matching deduplication in less than exponential time? \- Stack Overflow, https://stackoverflow.com/questions/7196053/fuzzy-matching-deduplication-in-less-than-exponential-time 33\. How to use dynamic programming through Levenshtein algorithm (in Javascript), https://stackoverflow.com/questions/33182892/how-to-use-dynamic-programming-through-levenshtein-algorithm-in-javascript 34\. Needleman–Wunsch algorithm \- Wikipedia, https://en.wikipedia.org/wiki/Needleman%E2%80%93Wunsch\_algorithm 35\. Sequence Alignment \- UConn Health, https://health.uconn.edu/bioinformatics/wp-content/uploads/sites/162/2017/11/Alignment\_2016.pdf 36\. smith\_waterman: Align text using Smith-Waterman \- RDocumentation, https://www.rdocumentation.org/packages/text.alignment/versions/0.1.0/topics/smith\_waterman 37\. Diff Match Patch is a high-performance library in multiple languages that manipulates plain text. \- GitHub, https://github.com/google/diff-match-patch 38\. fast-diff \- NPM, https://www.npmjs.com/package/fast-diff 39\. How does ChatGPT stream text smoothly without React UI lag? : r/reactjs \- Reddit, https://www.reddit.com/r/reactjs/comments/1nh05xb/how\_does\_chatgpt\_stream\_text\_smoothly\_without/ 40\. Repeating double text when voice typing solved : r/GooglePixel \- Reddit, https://www.reddit.com/r/GooglePixel/comments/t3ga28/repeating\_double\_text\_when\_voice\_typing\_solved/ 41\. TypeIt | The most versatile JavaScript typewriter effect library on the planet., https://www.typeitjs.com/ 42\. Animate streaming text with a one-line hook \- YouTube, https://www.youtube.com/watch?v=vgICBsz5Qtc 43\. ChatGPT Text Streaming: “Typing Effect” with OpenAI's API and Javascript / PHP / Ajax, https://dekraker.medium.com/chatgpt-text-streaming-typing-effect-with-openais-api-and-javascript-php-ajax-85bcef4e60eb 44\. Smooth Text Streaming in AI SDK v5 | Upstash Blog, https://upstash.com/blog/smooth-streaming 45\. Real-time AI in Next.js: How to stream responses with the Vercel AI SDK \- LogRocket Blog, https://blog.logrocket.com/nextjs-vercel-ai-sdk-streaming/ 46\. These are Design Principles for real-time captions in video calls \- UX Collective, https://uxdesign.cc/these-are-design-principles-for-real-time-captions-in-video-calls-325b8906767e