# Product Context: Session Scribe

## Problem Statement
Dungeons & Dragons (D&D) groups playing remotely via Discord/VTTs generate hours of improvised dialogue that is lost immediately after being spoken. Players want to review session notes, recall character names, and search past decisions. DMs need to track plot threads across multi-month campaigns.

## Solution
**Session Scribe** is a full-stack application that captures, transcribes, and diarizes D&D gameplay audio in near real-time, running entirely on consumer hardware.

## Target Users
1. **Primary**: Remote D&D groups using Discord + VTTs (Roll20, Foundry)
2. **Secondary**: In-person groups wanting automatic session notes
3. **Tertiary**: Podcast producers (D&D actual-play content creators)

## Core Value Propositions
1. **Privacy**: No cloud APIs; all processing local/self-hosted
2. **Cost**: Free to run (vs $10+/session for cloud transcription)
3. **Accuracy**: Optimized for fantasy vocabulary (character names, spells, locations)
4. **Real-time**: Live transcript displayed during gameplay (2-4s latency)

## User Journey (Phase 3+)
1. User opens web app, clicks "Start Recording"
2. Browser prompts for microphone + screen share (with system audio)
3. React app mixes audio streams, sends to backend via WebSocket
4. Backend transcribes + diarizes, sends JSON back to frontend
5. UI displays live log: `[Dungeon Master]: "Roll for initiative!"`
6. User can rename speakers: `speaker_0` → `"Dungeon Master"`
7. Session auto-saves to JSON file for later export/search

## Technical Differentiators
- **Dual-source audio capture**: Mic + system audio (Discord/music) mixed in-browser
- **Streaming diarization**: Incremental speaker clustering (not batch processing)
- **Prompt engineering**: Initial prompt injection for D&D vocabulary
- **Graceful degradation**: Auto-switches to smaller model if GPU unavailable

## Success Metrics (MVP)
- RTF < 1.0 (real-time capable) on RTX 3060
- WER (Word Error Rate) < 10% on fantasy vocabulary
- System handles 4-hour sessions without memory leaks
- Diarization accuracy > 85% for 4-speaker sessions

## Out of Scope (MVP)
- True overlapping speech separation (source separation too expensive)
- Multi-language support (English-only for MVP)
- Mobile app (browser-only)
- Cloud hosting (self-hosted only)

## Competitive Landscape
- **Otter.ai**: Cloud-based, expensive, poor with fantasy terms
- **Whisper API**: $0.006/min, privacy concerns, no diarization
- **Google Meet transcription**: No system audio capture, no speaker memory
- **Existing VTT tools**: None have integrated transcription

## Long-term Vision (Post-MVP)
- Semantic search: "When did we meet the blacksmith?"
- Character profile tracking: Auto-detect character names across sessions
- Campaign timeline: Generate visual timeline from transcript
- Export formats: PDF session notes, Obsidian markdown, Notion
