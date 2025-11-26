# UI

## High level design

Here is the design specification for the complete interface, organized by zone.

1. The Header: The "Status & Context" Zone
This area anchors the user, confirming what is being recorded and that the system is working. It should be minimal to avoid distraction.

Visuals:

Session Title: Editable text (e.g., "Q3 Design Review") in the top left.

The "Live" Pulse: A subtle, pulsing red indicator (🔴 04:23) showing recording duration. This heartbeat confirms the system hasn't frozen.

Participant Avatars: A cluster of small circular avatars showing who is currently detected in the session.

Behavior:

Dynamic Title: If the user hasn't named the session, the AI auto-generates a title based on the first few sentences (e.g., "Meeting about UX Patterns") rather than "Untitled Recording."

2. The Main Canvas: The "Story Stream"
This is the central stage. It occupies 70–80% of the screen width.

Speaker Diarization (The "Rail"):

Instead of repeating the speaker's name on every line, use a Left Rail design.

Avatar/Initial: Appears once at the start of a monologue.

Vertical Guide: A thin, faint colored line extends down from the avatar for the duration of their turn. This visually groups paragraphs, making it easy to scan who said what without cluttering the text ``.

The Text Body:

Typography: A highly legible serif or humanist sans-serif (like Inter or Merriweather) with generous line height (1.5em) to aid scanning.

Timestamps: These should be invisible by default to reduce noise. They appear in the left margin only when the user hovers over a paragraph ``.

The "Active" Block:

The most recent paragraph (where the "ghost typist" effect is happening) is fully opaque.

Older paragraphs slightly dim (e.g., 90% opacity) to subtly direct focus to the "now."

3. The "Intelligence" Sidebar (Right Panel)
While the center captures the verbatim record, the right sidebar captures the meaning. This prevents the user from needing to take manual notes.

Live Key Takeaways:

As the meeting progresses, an AI agent asynchronously extracts action items or decisions.

Animation: These drift in gently (fade-up) into a list.

Interaction: Clicking a takeaway (e.g., "• Update the Figma file") instantly scrolls the main transcript back to the exact moment that sentence was spoken ``.

Vocabulary/Keywords:

A "detected keywords" cloud or list that allows the user to quickly navigate to specific topics (e.g., "Budget", "Timeline").

4. The "Control Deck" (Bottom Bar)
This is the operational console. It floats slightly above the bottom edge of the screen, creating a "layered" depth effect.

The Audio Visualizer (Waveform):

A smooth, organic waveform sits in the center. It reacts to voice amplitude.

Purpose: It bridges the gap between sound and text. If the user stops speaking, the line goes flat. This provides immediate, visceral feedback that the microphone is active ``.

The Input Controls:

Microphone Toggle: Large, central button.

Highlight Button: A dedicated "Highlighter" icon. When clicked (or via hotkey H), it marks the current sentence in the live stream with a yellow background, flagging it for later review ``.

Accessibility Toggles:

A small "Aa" menu allows the user to instantly scale the text size or switch to "Dyslexic Friendly" fonts without diving into a settings menu [1].

5. Interaction Model: The "Sticky" Logic
The behavior of the page is just as important as the layout.

The "Magnet" Scroll:

By default, the view is "magnetized" to the bottom.

Breaking the Lock: If the user scrolls up to fix a typo or read a previous point, the magnet breaks. The transcript continues to generate below the fold.

Re-engaging: A small button labeled "⬇ Jump to Live" appears floating over the bottom-center text. Clicking it smooth-scrolls back to the bleeding edge and re-engages the magnet ``.

Summary of the Aesthetic
Palette: "Paper-like." Off-white background (#FAFAFA) with dark charcoal text (#1A1A1A) reduces eye strain compared to stark white.

Motion: Everything is fluid. Text doesn't "pop" in; it flows. Summaries don't "snap" in; they fade up. The waveform moves like liquid.

Metaphor: The interface should feel less like a "terminal" and more like a "living document" that is writing itself.

## Behavior

Here is a breakdown of the optimal visual and behavioral design:

1. Visual Anatomy (The "Look")
The text stream is divided into two distinct visual states to manage user expectations regarding accuracy.

The Committed Zone (History):

Appearance: High-contrast text (e.g., Solid Black #000000 or Dark Grey #333333 on light mode).

Typography: Standard weight.

Meaning: This text has been fully processed, deduplicated, and confirmed by the server. It will not change. It is "safe" to read and quote.

The Interim Zone (The "Bleeding Edge"):

Appearance: Low-contrast text (e.g., Light Grey #999999 or #AAAAAA).

Typography: Often styled slightly differently—either lighter font weight or italicized—to subtly indicate "instability."

Meaning: This is the current hypothesis. It is volatile and may change, shift, or be deleted as more audio context arrives.

The Active Cursor (The "Pulse"):

Appearance: A blinking block ▋ or a pipe | character, often colored (e.g., blue or brand color) rather than black.

Behavior: It sits at the very end of the Interim Zone, pulsing to indicate the system is actively listening, even if no text is currently being generated (during silence).

1. Behavioral Dynamics (The "Feel")
The behavior is choreographed to mask the robotic nature of the data stream.

The "Wave" of Stabilization:

Instead of text popping in block-by-block, imagine a "wave" of color moving left-to-right.

New words appear in Grey at the far right.

As the ASR engine confirms confidence, the Black color flows into the grey text from the left, effectively "locking it in." This visual transition (often a CSS transition of 200ms) signals validity without jarring layout shifts.

Variable-Speed Typewriter Entry:

Raw ASR data arrives in "packets" of 3–5 words. Displaying them instantly causes a jerky reading experience.

Behavior: The UI creates a micro-queue. Even if 5 words arrive instantly, the UI reveals them one character at a time (e.g., every 20–30ms).

Elasticity: If the speaker talks faster, the typing speed accelerates imperceptibly to catch up. If they slow down, the typing slows. This creates a fluid, organic "ghost typist" effect.

Seamless Stitching (The "Morph"):

Scenario: The screen shows "going to the" (Grey). The new update says "going to the store" (Black).

Behavior: The UI does not delete "going to the" and reprint "going to the store." Instead, it detects the overlap. The existing words "going to the" simply flash from Grey to Black, and the word "store" types out at the end. This prevents the "jitter" or "flicker" that causes eye strain.

3. Scroll Physics
Smart Sticky Scrolling:

Default: The view is pinned to the bottom pixel. As new text types in, the page pushes up.

User Override: If the user scrolls up even one pixel, the "sticky" logic disengages immediately. The text continues to append below the fold, out of sight, ensuring the user's reading position doesn't jump.

Re-engagement: A floating button ("⬇ Resume") appears. Clicking it smooth-scrolls the user back to the live edge and re-engages the lock.
