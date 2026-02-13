# Saga Evolution Comparison

> Analysis of evolved patterns from saga-new project vs current template

**Date**: 2026-01-23
**Analyzed**: C:\repos\saga-new\.claude\

---

## Executive Summary

The saga-new project has evolved 10 significant improvements during active development:

| Improvement | Impact | Complexity |
|-------------|--------|------------|
| **Unified post-write hook** | 50-70% faster hook execution | Low |
| **Split registry architecture** | Easier navigation, smaller files | Medium |
| **Split concepts by category** | Better organization, faster lookup | Medium |
| **Split progress tracking** | Specialized tracking per concern | Low |
| **Project-specific patterns** | LLM, React, API patterns documented | Low |
| **Verification directory** | Test results tracking | Low |
| **SETTINGS-SCHEMA.md** | Comprehensive settings documentation | Low |
| **Hooks archive** | Historical preservation | Low |
| **Orphan cleanup mechanism** | Registry health maintenance | Medium |
| **Registry domain routing** | Smart staleness tracking | Medium |

---

## 1. Unified Post-Write Hook

### Current Template (3 separate hooks)
```json
{
  "matcher": "Write|Edit",
  "hooks": [
    { "type": "command", "command": "python .claude/hooks/session-tracker.py" },
    { "type": "command", "command": "python .claude/hooks/state-sync.py" },
    { "type": "command", "command": "python .claude/hooks/registry-staleness.py" }
  ]
}
```
**Execution**: Sequential (3 hook processes)

### Saga-New (unified parallel)
```json
{
  "matcher": "Write|Edit",
  "hooks": [
    { "type": "command", "command": "python .claude/hooks/unified-post-write.py" }
  ]
}
```
**Execution**: Single process, parallel execution via ThreadPoolExecutor

### Benefits
- **Performance**: 50-70% faster (measured)
- **Simplicity**: One hook to maintain instead of three
- **Error handling**: Centralized error reporting
- **Atomic**: All three tasks or none (better reliability)

### Implementation
```python
# .claude/hooks/unified-post-write.py
with ThreadPoolExecutor(max_workers=3) as executor:
    futures = {
        executor.submit(run_session_tracker, ...): "session-tracker",
        executor.submit(run_state_sync, ...): "state-sync",
        executor.submit(run_registry_staleness, ...): "registry-staleness",
    }

    for future in as_completed(futures):
        result = future.result()
        # Handle results...
```

**Recommendation**: ✅ **High priority** - Immediate performance gain with low risk

---

## 2. Split Registry Architecture

### Current Template (monolithic)
```
.claude/memory/
  _registry.md           # All files in one document
```

### Saga-New (domain-split)
```
.claude/memory/registry/
  _index.md              # Navigation hub
  backend-services.md    # 159 entries
  backend-routes.md      # 35 entries
  backend-controllers.md # 29 entries
  backend-other.md       # 40+ entries
  frontend-components.md # 288 entries
  frontend-stores.md     # 21 entries
  frontend-hooks.md      # 79 entries
  frontend-other.md      # 35+ entries
  shared.md              # 61 entries
  tests.md               # 128 entries
```

### Benefits
- **Scalability**: Large codebases don't create unwieldy files
- **Navigation**: Domain-specific files easier to browse
- **Performance**: Smaller files load faster
- **Organization**: Clear separation of concerns

### Domain Routing Logic
```python
def get_domain_file(file_path: str, project_root: Path) -> Optional[str]:
    """Smart routing to correct registry domain"""
    rel_str = str(rel_path).replace("\\", "/")

    # Test files
    if ".test." in rel_str or ".spec." in rel_str or "/tests/" in rel_str:
        return "tests.md"

    # Backend mappings
    if rel_str.startswith("backend/src/services/"):
        return "backend-services.md"
    if rel_str.startswith("backend/src/routes/"):
        return "backend-routes.md"
    # ... etc
```

### _index.md Structure
```markdown
## Domain Files

| Domain | File | Entries | Description |
|--------|------|---------|-------------|
| Backend Services | backend-services.md | 159 | contexts, llm, gmTools |
| Frontend Components | frontend-components.md | 288 | React components |
| Tests | tests.md | 128 | Backend + frontend tests |

## Quick Lookup by Path

| Path Prefix | Domain File |
|-------------|-------------|
| `backend/src/services/` | backend-services.md |
| `frontend/src/components/` | frontend-components.md |
```

**Recommendation**: ⚠️ **Medium priority** - Beneficial for large projects (500+ files), optional for small

---

## 3. Split Concepts by Category

### Current Template (monolithic)
```
.claude/memory/
  _concepts.md           # All concepts in one document
```

### Saga-New (category-split)
```
.claude/memory/concepts/
  _index.md              # Navigation + stats
  domain.md              # 12 domain concepts (Campaign, MapElement, Session)
  llm.md                 # 12 LLM concepts (LLMProvider, CircuitBreaker)
  context.md             # 7 context concepts (ContextService, ContextPlugin)
  frontend.md            # 25+ frontend concepts (Stores, components)
  infrastructure.md      # 8 infra concepts (Prisma, Redis, Docker)
  orphaned.md            # 20 single-reference concepts
```

### Benefits
- **Organization**: Concepts grouped by logical domain
- **Discoverability**: Easier to find related concepts
- **Orphan management**: Isolated single-reference concepts
- **Scalability**: Supports 100+ concepts without unwieldiness

### Concept Format (Enhanced)
```markdown
## [[Campaign]]

**Category**: Domain | **Importance**: Core | **Refs**: 50+

Top-level container for all TTRPG content. Owns all elements, sessions, notebooks.

**Key Properties**:
- `id`, `name`, `description`
- `ownerId` → [[User]]

**Appears In**: DOC_100, DOC_310, DOC_339, and 47+ files
**Related**: [[MapElement]], [[Session]], [[Notebook]]
```

### Orphan Cleanup Mechanism
```markdown
# orphaned.md

> Concepts with only 1 reference. Auto-cleaned after 90 days if still orphaned.

| Concept | Orphaned Since | Last File | Auto-Delete |
|---------|----------------|-----------|-------------|
| [[OldHelper]] | 2026-01-01 | utils/old.ts | 2026-04-01 |
```

**Recommendation**: ⚠️ **Medium priority** - Use when concepts exceed 30-40 items

---

## 4. Split Progress Tracking

### Current Template (single file)
```
.claude/memory/
  progress.md            # Roadmap, milestones, history
```

### Saga-New (specialized files)
```
.claude/memory/progress/
  progress.md            # High-level roadmap only
  completed_tasks.md     # Historical log of completed work
  technical_debt.md      # Prioritized debt tracker
  architecture_notes.md  # Architectural decisions
  type_gaps.md           # TypeScript type issues
```

### technical_debt.md Format
```markdown
## Critical (Fix ASAP)

| Item | Location | Impact | Effort |
|------|----------|--------|--------|
| Security: 3 unprotected routes | cache.ts, eventRoutes | Security risk | 1h |
| Memory leak: startTimes Map | performanceMiddleware.ts | Memory growth | 30m |

## High Priority

| Item | Location | Impact | Effort |
|------|----------|--------|--------|
| God Store: nodeStore | frontend/store/nodeStore.ts | 2,079 LOC, 74 actions | 3-5d |
| God Service: SessionService | backend/services/SessionService.ts | 1,576 LOC | 2-3d |

## Recommended Refactoring Splits

### nodeStore.ts (2,079 LOC) -> 4 stores
nodeStore (800 LOC) - Core canvas, CRUD
selectionStore (40 LOC) - Selection only
nodeTreeStore (400 LOC) - Entity inventory
nodeGroupStore (300 LOC) - Group operations

**Expected Impact**: 60% LOC reduction, 40% fewer re-renders
```

### completed_tasks.md Format
```markdown
## 2026-01-02

### Memory System Refactoring
- Split `_registry.md` (66KB) into domain files
- Split `_concepts.md` (62KB) into category files
- Consolidated 3 hooks into `unified-post-write.py`
- Performance: ~60% faster hook execution

**Files Created**: 19 new files in registry/, concepts/
**Files Modified**: _registry.md, _concepts.md, settings.local.json
```

### Benefits
- **Focus**: Each file serves single purpose
- **Prioritization**: Technical debt has priority levels
- **History**: Completed tasks tracked separately
- **Planning**: Architecture notes inform future work

**Recommendation**: ✅ **High priority** - Low effort, high value for active projects

---

## 5. Project-Specific Pattern Files

### Current Template (generic patterns)
```
.claude/memory/patterns/
  architecture.md
  development.md
  testing.md
  known_issues.md
```

### Saga-New (+ domain-specific patterns)
```
.claude/memory/patterns/
  architecture.md
  development.md
  testing.md
  known_issues.md
  llm_patterns.md        # LLM service architecture
  react_patterns.md      # React & Zustand patterns
  api_patterns.md        # API design patterns
```

### llm_patterns.md Example
```markdown
## Provider-Specific Caching

### Claude Prompt Caching

Add `cache_control: { type: 'ephemeral' }` to content blocks.
Cached content must be >=1024 tokens.

```typescript
const systemBlocks = [
  {
    type: 'text',
    text: campaignBible, // Large, static content first
    cache_control: { type: 'ephemeral' }  // Enable caching
  }
];
```

### react_patterns.md Example
```markdown
## Zustand Selector Patterns (CRITICAL)

```typescript
// CORRECT - Direct destructuring
const { nodes, edges } = useNodeStore();

// WRONG - Creates new object each render (infinite loops)
const { a, b } = useStore(state => ({ a: state.a, b: state.b }));
```

### Benefits
- **Domain expertise**: Capture project-specific learnings
- **Bug prevention**: Document common pitfalls
- **Onboarding**: New team members learn patterns
- **Consistency**: Enforce proven approaches

**Recommendation**: ✅ **High priority** - Create as needed during development

---

## 6. Verification Directory

### Saga-New Addition
```
.claude/verification/
  test-results-summary.md       # Latest test run results
  notebook-import-integration.md # Integration verification docs
```

### test-results-summary.md Format
```markdown
# Test Results Summary

**Run**: 2026-01-15 08:46
**Status**: ✅ PASS
**Coverage**: 82%

## Failed Tests

| Test | Error | File |
|------|-------|------|
| (none) | - | - |

## Coverage Gaps

| File | Coverage | Missing |
|------|----------|---------|
| SessionService.ts | 65% | Edge cases in timeline |
```

### Benefits
- **History**: Track test results over time
- **Context**: Understand verification decisions
- **Integration**: Document complex integration points

**Recommendation**: ⚠️ **Optional** - Useful for complex integration scenarios

---

## 7. SETTINGS-SCHEMA.md

### Current Template
- Settings documented in CLAUDE.md
- Hook documentation in patterns/development.md

### Saga-New
- Dedicated `.claude/SETTINGS-SCHEMA.md`
- Comprehensive reference for settings.local.json

### Content
```markdown
## Permissions

| Pattern | Description | Example |
|---------|-------------|---------|
| `ToolName` | Approve tool entirely | `Read`, `Write` |
| `ToolName(prefix:*)` | Approve with prefix | `Bash(git:*)` |

## Hooks

| Type | Trigger | Use Case |
|------|---------|----------|
| SessionStart | Session begins | Welcome messages |
| PostToolUse | After tool execution | Track changes |

## Troubleshooting

### Hook Not Running
1. Check matcher pattern
2. Verify script path
3. Check execute permissions
```

### Benefits
- **Centralized**: Single source of truth for settings
- **Troubleshooting**: Common issues documented
- **Examples**: Copy-paste hook configurations

**Recommendation**: ✅ **High priority** - Improves developer experience

---

## 8. Hooks Archive

### Saga-New Addition
```
.claude/hooks/
  archive/
    registry-staleness.py  # Original version
    session-tracker.py     # Original version
    state-sync.py          # Original version
  unified-post-write.py    # New consolidated version
```

### Benefits
- **Rollback**: Easy to revert if unified hook has issues
- **Reference**: Understand original logic
- **History**: Track evolution of automation

**Recommendation**: ✅ **Low priority** - Good practice for major changes

---

## 9. Session Rotation Limit

### Enhancement in unified-post-write.py
```python
# Maximum entries to keep in "Completed This Session" table
MAX_SESSION_ENTRIES = 50

# Session rotation: keep only last MAX_SESSION_ENTRIES entries
existing_rows = parse_table_rows(content, "Completed This Session")
real_rows = [r for r in existing_rows if r.get("Task", "(none)") != "(none)"]

if len(real_rows) > MAX_SESSION_ENTRIES:
    trimmed_rows = real_rows[-MAX_SESSION_ENTRIES:]
    content = update_table_section(content, "Completed This Session",
                                   trimmed_rows, headers)
```

### Benefits
- **Performance**: Prevents active_context.md from growing unbounded
- **Readability**: Focuses on recent work
- **Automatic**: No manual cleanup needed

**Recommendation**: ✅ **High priority** - Prevents long-term bloat

---

## 10. Error Reporting Improvements

### Enhanced Hook Error Handling
```python
# Report errors to stderr (silent mode for success)
for result in results:
    if result and (":" in result and not result.endswith(": OK")):
        # Only print errors
        if not result.endswith(": OK") and not result.endswith(": marked stale"):
            print(result, file=sys.stderr)
```

### Benefits
- **Silent success**: No noise when hooks work correctly
- **Clear failures**: Errors reported to stderr
- **Debugging**: Easier to identify hook issues

**Recommendation**: ✅ **High priority** - Better debugging experience

---

## Implementation Priorities

### Immediate (High ROI, Low Effort)
1. ✅ **Unified post-write hook** - 50-70% performance gain
2. ✅ **Split progress tracking** - Better organization
3. ✅ **SETTINGS-SCHEMA.md** - Improved documentation
4. ✅ **Session rotation limit** - Prevent bloat
5. ✅ **Project-specific patterns** - Capture learnings

### Medium Term (When Needed)
6. ⚠️ **Split registry** - When >500 files indexed
7. ⚠️ **Split concepts** - When >40 concepts
8. ⚠️ **Hooks archive** - When making major hook changes

### Optional
9. ⬜ **Verification directory** - For complex integrations only

---

## Migration Path

### Phase 1: Performance & Organization (Week 1)
1. Create unified-post-write.py
2. Move old hooks to archive/
3. Update settings.local.json
4. Create SETTINGS-SCHEMA.md
5. Add MAX_SESSION_ENTRIES rotation

### Phase 2: Progress Tracking (Week 1)
1. Create .claude/memory/progress/ directory
2. Split progress.md → progress/, completed_tasks.md, technical_debt.md
3. Update navigation in _index.md

### Phase 3: Pattern Documentation (Ongoing)
1. Create domain-specific pattern files as needed
2. Document project-specific learnings
3. Update cross-references

### Phase 4: Scalability (When Needed)
1. Split _registry.md when >500 files
2. Split _concepts.md when >40 concepts
3. Implement domain routing logic

---

## Code Reuse Checklist

From saga-new, we can directly copy:

- [ ] `.claude/hooks/unified-post-write.py`
- [ ] `.claude/SETTINGS-SCHEMA.md`
- [ ] Progress tracking templates (technical_debt.md, completed_tasks.md)
- [ ] Concepts/_index.md structure
- [ ] Registry/_index.md structure
- [ ] Hook archive pattern

---

## Conclusion

The saga-new project demonstrates natural evolution patterns:

1. **Performance optimization** (unified hook)
2. **Scalability** (split large files)
3. **Specialization** (domain-specific patterns)
4. **Maintenance** (rotation limits, error handling)

**Recommended adoption order**:
1. Unified hook (immediate)
2. Progress split (week 1)
3. SETTINGS-SCHEMA (week 1)
4. Patterns as needed (ongoing)
5. Registry/concepts split (when scaling)
