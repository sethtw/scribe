# Session Scribe - Frontend

Real-time transcription and speaker diarization for D&D gameplay sessions.

## Phase 2: Audio Capture (CURRENT)

The frontend is built with **Vite + React + TypeScript** and implements dual-source audio capture using the Web Audio API.

### Features Implemented

✅ **Audio Capture**
- Microphone input capture via `getUserMedia()`
- System audio capture (Discord, game music) via `getDisplayMedia()`
- Web Audio API mixing with independent gain control
- Real-time VU meters for visual feedback

✅ **UI Components**
- AudioCapture control panel (start/stop recording)
- AudioLevelMeter (VU meters for mic and system audio)
- GainControls (sliders for adjusting audio levels)
- TranscriptViewer placeholder (ready for Phase 3)
- BrowserWarning (compatibility detection)

✅ **State Management**
- Zustand stores for audio state and transcript state
- React hooks for audio capture and audio context management

✅ **Type Safety**
- 100% TypeScript with strict mode
- Comprehensive type definitions for audio and transcript data

✅ **Testing**
- **125 tests passing** (Vitest + React Testing Library)
- Unit tests for all components, hooks, and utilities
- Coverage: Components, utilities, hooks

## Development

### Prerequisites
- Node.js 18+
- Modern browser with Web Audio API support (Chrome, Edge, or Opera recommended)

### Installation
```bash
npm install
```

### Development Server
```bash
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) to view the app.

### Build
```bash
npm run build    # Production build
npm run preview  # Preview production build
```

### Testing
```bash
npm test         # Run tests in watch mode
npm test -- --run  # Run tests once
```

### Linting
```bash
npm run lint     # Run ESLint
```

## Browser Compatibility

### ✅ Fully Supported
- **Chrome** 94+ (Windows, macOS, Linux)
- **Edge** 94+ (Windows, macOS)
- **Opera** 80+

### ⚠️ Partial Support
- **Firefox**: Microphone capture works, but **system audio capture NOT supported** on Windows due to Firefox limitations. Use Chrome/Edge for full functionality.

### ❌ Not Supported
- Safari (system audio capture not available)
- Mobile browsers (not optimized for mobile)

### Why These Browsers?
System audio capture requires `getDisplayMedia()` with the `audio` constraint. Firefox does not support capturing system audio via screen sharing on Windows.

## Architecture

```
frontend/
├── src/
│   ├── components/         # React components
│   │   ├── AudioCapture.tsx       # Main recording control
│   │   ├── AudioLevelMeter.tsx    # VU meter visualization
│   │   ├── GainControls.tsx       # Gain adjustment sliders
│   │   ├── TranscriptViewer.tsx   # Transcript display (Phase 3)
│   │   └── BrowserWarning.tsx     # Compatibility warning
│   ├── hooks/              # Custom React hooks
│   │   ├── useAudioCapture.ts     # Audio capture hook
│   │   └── useAudioContext.ts     # Audio context singleton
│   ├── lib/                # Core audio engine
│   │   ├── audioCapture.ts        # Dual-source audio capture
│   │   └── audioEncoder.ts        # Opus encoding wrapper
│   ├── store/              # Zustand state management
│   │   ├── audioStore.ts          # Audio state
│   │   └── transcriptStore.ts     # Transcript state
│   ├── types/              # TypeScript type definitions
│   │   ├── audio.ts               # Audio types
│   │   └── transcript.ts          # Transcript types
│   ├── utils/              # Utilities
│   │   └── audioValidation.ts     # Browser compatibility checks
│   ├── config/             # Configuration
│   │   └── audio.ts               # Audio config constants
│   └── __tests__/          # Test files (co-located with source)
```

## Configuration

Audio settings are defined in `src/config/audio.ts`:

```typescript
export const AUDIO_CONFIG = {
  sampleRate: 16000,      // 16kHz for Whisper compatibility
  channelCount: 1,        // Mono audio
  echoCancellation: true,
  noiseSuppression: true,
  autoGainControl: true,
};

export const GAIN_DEFAULTS = {
  microphone: 0,   // 0 dB (no gain)
  system: -15,     // -15 dB (attenuate system audio)
};
```

### Why -15dB for System Audio?
System audio (Discord, game music) is typically **10-20dB louder** than microphone input. Attenuating system audio ensures:
- Voice remains dominant in the mix
- ASR (Automatic Speech Recognition) focuses on speech
- Prevents clipping and distortion

## Troubleshooting

### "System audio not capturing"
- **Check browser**: Use Chrome or Edge (not Firefox)
- **Screen share permission**: Click "Share system audio" checkbox when prompted
- **Windows audio**: Ensure applications (Discord, Spotify) are playing audio

### "Microphone not detected"
- Check browser permissions (address bar icon)
- Verify microphone is connected and enabled in Windows settings
- Try refreshing the page and granting permissions again

### "No audio levels showing"
- Audio levels only update when recording is active
- Click "Start Recording" and grant both permissions
- Speak or play audio to see levels change

### "Build errors"
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Clear Vite cache
rm -rf node_modules/.vite
npm run dev
```

## Next Steps (Phase 3)

Phase 3 will add:
- WebSocket client for streaming audio to backend
- Real-time transcript display
- Speaker diarization UI (rename speakers, color coding)
- Session export (JSON, Markdown)

## Tech Stack

- **Framework**: React 19 + TypeScript
- **Build Tool**: Vite 7
- **State Management**: Zustand
- **Testing**: Vitest + React Testing Library
- **Linting**: ESLint
- **Audio**: Web Audio API, MediaStream Recording API

## License

See main repository LICENSE file.
