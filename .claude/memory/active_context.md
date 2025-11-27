# Current Focus: Pipeline Settings Panel for Performance Tuning

## Context

**Goal**: Create a Settings panel in the frontend that allows manual control and adjustment of pipeline configuration values before and during recording. This enables users to fine-tune transcription performance parameters for their specific audio environment and use case.

**Why This Matters**:
- Different recording environments require different VAD sensitivity
- Users may prefer faster interim updates vs. more stable output
- Multi-speaker sessions may need different silence thresholds than single-speaker
- Performance tuning is iterative and requires real-time feedback

**Parameters to Expose**:

### VAD Configuration
| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `vad_threshold` | 0.5 | 0.0-1.0 | Speech detection confidence threshold (higher = stricter) |
| `min_speech_duration_ms` | 250 | 50-1000 | Minimum speech duration to trigger processing |
| `min_silence_duration_ms` | 200 | 50-500 | Silence duration to trigger buffer decode |

### InferencePipeline Configuration
| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `min_silence_to_segment` | 0.3s | 0.1-2.0 | Silence duration to end speech segment |
| `min_speech_duration` | 0.5s | 0.1-3.0 | Minimum speech length to transcribe |
| `max_segment_duration` | 5.0s | 2.0-30.0 | Force transcription after N seconds |
| `inactivity_timeout` | 3.0s | 1.0-10.0 | Flush pending audio after N seconds silence |
| `interim_interval` | 1.5s | 0.5-5.0 | Interval between interim updates |
| `max_interim_duration` | 3.0s | 1.0-10.0 | Cap interim transcription window |

### Additional Parameters (Optional)
| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `max_buffer_seconds` | 30 | 10-60 | Maximum audio buffer size |
| `overlap_threshold` | 0.3 | 0.1-0.9 | Speaker overlap detection threshold |

## Plan

### Step 1: Define Backend Pipeline Configuration Types
**Goal**: Create type-safe dataclass for pipeline configuration with validation

**Files to Create/Modify**:
1. `backend/src/types.py` - Add `PipelineConfig` dataclass
   - All configurable parameters with type hints
   - Validation methods for value ranges
   - `from_dict()` and `to_dict()` for serialization
   - Default values matching current pipeline defaults

**Testing**:
- [ ] Write unit tests for `PipelineConfig` validation
- [ ] Test serialization round-trip
- [ ] Test boundary value handling

---

### Step 2: Add Configuration WebSocket Message Type
**Goal**: Extend WebSocket protocol to handle configuration updates

**Files to Modify**:
1. `backend/src/websocket_types.py` - Add `ConfigurationMessage` dataclass
   - `type: "configuration"`
   - `config: dict[str, Any]` containing pipeline settings
   - `apply_immediately: bool` flag for mid-session updates

2. Update `parse_client_message()` to handle `configuration` type

**Testing**:
- [ ] Write unit tests for ConfigurationMessage serialization
- [ ] Test parsing unknown config fields (forward compatibility)

---

### Step 3: Add Pipeline Configuration Method
**Goal**: Enable runtime configuration of InferencePipeline

**Files to Modify**:
1. `backend/src/pipeline.py` - Add `configure()` method
   - Accept `PipelineConfig` dataclass
   - Update VAD threshold if VAD is enabled
   - Update all pipeline timing parameters
   - Log configuration changes
   - Validate values are in acceptable ranges

2. `backend/src/vad.py` - Add `set_threshold()` method
   - Allow runtime threshold adjustment without reinitializing model

**Testing**:
- [ ] Unit test `configure()` with valid config
- [ ] Test config validation rejects out-of-range values
- [ ] Test partial config (only some fields specified)

---

### Step 4: Integrate Configuration into WebSocket Server
**Goal**: Handle configuration messages from clients

**Files to Modify**:
1. `backend/src/websocket_server.py`
   - Add `handle_configuration_message()` function
   - Apply configuration to global `pipeline` instance
   - Send acknowledgment status message to client
   - Optional: Broadcast config to all clients for sync

2. Update `websocket_endpoint()` to route configuration messages

**Testing**:
- [ ] Integration test: send config via WebSocket, verify pipeline updated
- [ ] Test config sent before recording starts
- [ ] Test config sent during active recording

---

### Step 5: Define Frontend Pipeline Config Types
**Goal**: TypeScript types mirroring backend configuration

**Files to Create**:
1. `frontend/src/types/pipelineConfig.ts`
   - `PipelineConfig` interface with all parameters
   - `VADConfig` interface subset
   - Default values exported as constants
   - Validation utility functions

**Testing**:
- [ ] Type tests (compile-time verification)

---

### Step 6: Create Pipeline Settings Store
**Goal**: Zustand store for settings state management

**Files to Create**:
1. `frontend/src/store/pipelineConfigStore.ts`
   - State: current config, pending config, isApplied flag
   - Actions: updateConfig, resetToDefaults, applyConfig
   - Persist to localStorage for user preferences
   - Track if config has been sent to backend

**Testing**:
- [ ] Unit tests for store actions
- [ ] Test localStorage persistence
- [ ] Test reset to defaults

---

### Step 7: Create Pipeline Settings Component
**Goal**: UI component for adjusting pipeline parameters

**Files to Create**:
1. `frontend/src/components/PipelineSettings.tsx`
   - Collapsible/expandable settings panel
   - Grouped by category (VAD, Timing, Advanced)
   - Range sliders with value display (similar to GainControls)
   - "Apply" button to send to backend
   - "Reset to Defaults" button
   - Visual indicator showing if applied or pending

2. `frontend/src/components/PipelineSettings.css`
   - Dark theme consistent with existing components
   - Slider styling matching GainControls
   - Category headers with subtle dividers

3. `frontend/src/components/PipelineSettings.test.tsx`
   - Render tests
   - User interaction tests (slider changes, button clicks)
   - Accessibility tests (ARIA labels)

**Testing**:
- [ ] All component tests passing
- [ ] Accessibility audit (ARIA, keyboard navigation)

---

### Step 8: Integrate Settings into WebSocket Hook
**Goal**: Send configuration to backend when recording starts

**Files to Modify**:
1. `frontend/src/hooks/useWebSocket.ts`
   - Import pipeline config store
   - Send `configuration` message on `start_recording`
   - Add `sendConfiguration()` function for manual sends
   - Handle configuration acknowledgment from server

2. `frontend/src/lib/websocketClient.ts` (if exists)
   - Add `sendConfiguration()` method

**Testing**:
- [ ] Unit tests for configuration message sending
- [ ] Integration test with mock WebSocket

---

### Step 9: Add Settings Panel to UI Layout
**Goal**: Integrate settings panel into main application layout

**Files to Modify**:
1. `frontend/src/App.tsx`
   - Add PipelineSettings component to layout
   - Position: Below GainControls or in collapsible sidebar
   - Settings should be accessible before recording
   - Consider "Advanced Settings" toggle to hide complexity

2. `frontend/src/App.css`
   - Layout adjustments for settings panel
   - Responsive design considerations

**Testing**:
- [ ] Visual regression check
- [ ] Mobile responsiveness
- [ ] Settings visible before recording starts

---

### Step 10: Add Configuration Presets (Optional Enhancement)
**Goal**: Quick-select presets for common scenarios

**Files to Modify**:
1. `frontend/src/config/pipelinePresets.ts`
   - "Default" preset (balanced)
   - "Responsive" preset (lower latency, more interim updates)
   - "Stable" preset (higher quality, fewer partials)
   - "Multi-Speaker" preset (optimized for multiple speakers)
   - "Quiet Room" preset (lower VAD threshold)
   - "Noisy Room" preset (higher VAD threshold)

2. Update `PipelineSettings.tsx` with preset dropdown

**Testing**:
- [ ] Test preset application
- [ ] Test preset doesn't override user customizations unexpectedly

---

### Step 11: End-to-End Integration Testing
**Goal**: Verify complete flow from UI to pipeline behavior

**Manual Testing Protocol**:
1. Start application, open settings panel
2. Adjust VAD threshold, observe change in responsiveness
3. Lower `interim_interval`, verify more frequent updates
4. Increase `max_segment_duration`, verify longer segments
5. Test preset application
6. Test settings persistence across page reload
7. Test settings sent correctly when recording starts

**Automated Tests**:
- [ ] E2E test: Change settings → Start recording → Verify config received
- [ ] E2E test: Change settings mid-recording → Verify applied

---

### Step 12: Documentation
**Goal**: Document the settings for users

**Files to Modify**:
1. `frontend/README.md`
   - Add "Pipeline Settings" section
   - Parameter descriptions and recommended ranges
   - Preset descriptions

2. `DOCKER.md`
   - Note that settings are stored in browser localStorage
   - Backend environment variables override frontend settings

---

## Files to Create (Summary)

**Backend (4 files)**:
1. `backend/src/types.py` - Add `PipelineConfig` dataclass
2. `backend/src/websocket_types.py` - Add `ConfigurationMessage`
3. `backend/src/pipeline.py` - Add `configure()` method
4. `backend/src/vad.py` - Add `set_threshold()` method (modification)

**Backend Tests (1 file)**:
5. `backend/tests/test_pipeline_config.py` - Configuration tests

**Frontend (4 files)**:
6. `frontend/src/types/pipelineConfig.ts` - TypeScript types
7. `frontend/src/store/pipelineConfigStore.ts` - Zustand store
8. `frontend/src/components/PipelineSettings.tsx` - Settings UI
9. `frontend/src/components/PipelineSettings.css` - Styling

**Frontend Tests (2 files)**:
10. `frontend/src/store/pipelineConfigStore.test.ts` - Store tests
11. `frontend/src/components/PipelineSettings.test.tsx` - Component tests

**Configuration (1 file)**:
12. `frontend/src/config/pipelinePresets.ts` - Preset configurations

---

## External Dependencies

**No new dependencies required**. Uses existing:
- Zustand (frontend state)
- FastAPI dataclasses (backend types)
- React (UI components)

---

## Risk Assessment

### Low Risk
1. **Type Definitions**: Adding types is additive, no breaking changes
2. **Optional Configuration**: Backend continues working if no config sent

### Medium Risk
1. **Runtime Config Changes**: Changing config mid-session could cause edge cases
   - Mitigation: Only apply full config on recording start
   - Mitigation: Validate all values before applying

2. **LocalStorage Quota**: Storing config in localStorage
   - Mitigation: Config is small (<1KB), no concern

### High Risk
1. **Performance Regression**: Very aggressive settings (low thresholds) could overwhelm
   - Mitigation: Hard limits on ranges in validation
   - Mitigation: Documentation warnings for extreme values

---

## Success Criteria

Phase is COMPLETE when:
- [ ] Backend `PipelineConfig` dataclass created with validation
- [ ] WebSocket `configuration` message type implemented
- [ ] Pipeline `configure()` method working and tested
- [ ] Frontend settings store with localStorage persistence
- [ ] `PipelineSettings` component renders with all parameters
- [ ] Settings sent to backend on recording start
- [ ] Settings can be changed before recording
- [ ] At least 3 presets available
- [ ] All new tests passing
- [ ] Documentation updated

---

## Approval Required

**This plan proposes**:
- 4 backend files modified/created
- 5 frontend files created
- 3 test files created
- ~800-1000 lines of new code
- ~15-20 new unit tests

**Breaking changes**: None (configuration is optional, defaults preserved)

**Next step**: Once approved, proceed with **Step 1** (Define Backend Pipeline Configuration Types).
