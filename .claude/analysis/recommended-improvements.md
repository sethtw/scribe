# Recommended Improvements for Claude Project Template

> Actionable improvements based on saga-new evolution

**Priority**: High-impact, low-effort improvements first

---

## Quick Wins (Implement Now)

### 1. Unified Post-Write Hook ⚡ PRIORITY

**Impact**: 50-70% faster hook execution
**Effort**: 2 hours
**Risk**: Low (can archive old hooks as backup)

**Action Items**:
- [ ] Copy `unified-post-write.py` from saga-new
- [ ] Create `.claude/hooks/archive/` directory
- [ ] Move current hooks to archive:
  - `session-tracker.py` → `archive/session-tracker.py`
  - `state-sync.py` → `archive/state-sync.py`
  - `registry-staleness.py` → `archive/registry-staleness.py`
- [ ] Update `.claude/settings.local.json`:
  ```json
  "PostToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "command",
          "command": "python .claude/hooks/unified-post-write.py"
        }
      ]
    }
  ]
  ```
- [ ] Test with a few file edits
- [ ] Verify all three tracking mechanisms work

**Files to modify**:
- `.claude/settings.local.json`
- `.claude/hooks/unified-post-write.py` (new)

---

### 2. Session Rotation Limit ⚡ PRIORITY

**Impact**: Prevents active_context.md from growing unbounded
**Effort**: 15 minutes
**Risk**: None (only affects table size)

**Implementation**: Already included in unified-post-write.py

```python
MAX_SESSION_ENTRIES = 50  # Keep last 50 completed tasks
```

**Benefit**: Older projects won't have 500-line tables in active_context.md

---

### 3. SETTINGS-SCHEMA.md 📚

**Impact**: Better developer experience, easier troubleshooting
**Effort**: 1 hour
**Risk**: None (documentation only)

**Action Items**:
- [ ] Copy `.claude/SETTINGS-SCHEMA.md` from saga-new
- [ ] Adapt to template (remove saga-specific references)
- [ ] Update CLAUDE.md to reference SETTINGS-SCHEMA.md
- [ ] Add link in _index.md

**Content to include**:
- Permission patterns with examples
- Hook types and matchers
- Troubleshooting common issues
- Example hook configurations

---

### 4. Split Progress Tracking 📊

**Impact**: Better organization, specialized tracking
**Effort**: 1 hour
**Risk**: Low (existing progress.md preserved)

**Action Items**:
- [ ] Create `.claude/memory/progress/` directory
- [ ] Create `completed_tasks.md` template
- [ ] Create `technical_debt.md` template
- [ ] Create `architecture_notes.md` template
- [ ] Create `type_gaps.md` template (optional, TypeScript projects)
- [ ] Update `progress.md` to be roadmap-only
- [ ] Update `_index.md` navigation

**Template Structure**:

```
.claude/memory/progress/
  completed_tasks.md     # Historical log (date-based sections)
  technical_debt.md      # Priority levels: Critical, High, Medium, Low
  architecture_notes.md  # Key decisions and rationale
  type_gaps.md           # TypeScript type issues (optional)
```

---

## Medium Priority (When Scaling)

### 5. Split Registry Architecture 🗂️

**When**: Registry exceeds 500 files OR file size >50KB
**Impact**: Better navigation, smaller files
**Effort**: 4 hours
**Risk**: Medium (requires domain routing logic)

**Action Items**:
- [ ] Create `.claude/memory/registry/` directory
- [ ] Create domain-specific registry files:
  - `backend-services.md`
  - `backend-routes.md`
  - `backend-controllers.md`
  - `backend-other.md`
  - `frontend-components.md`
  - `frontend-stores.md`
  - `frontend-hooks.md`
  - `frontend-other.md`
  - `shared.md`
  - `tests.md`
- [ ] Create `registry/_index.md` navigation hub
- [ ] Implement `get_domain_file()` in registry-staleness logic
- [ ] Migrate existing registry entries to domain files
- [ ] Update `_registry.md` to be navigation-only

**Domain Routing Example**:
```python
def get_domain_file(file_path: str, project_root: Path) -> Optional[str]:
    rel_str = str(rel_path).replace("\\", "/")

    # Tests
    if ".test." in rel_str or "/tests/" in rel_str:
        return "tests.md"

    # Backend
    if rel_str.startswith("src/services/"):
        return "backend-services.md"
    if rel_str.startswith("src/routes/"):
        return "backend-routes.md"

    # Frontend
    if rel_str.startswith("src/components/"):
        return "frontend-components.md"

    return None
```

---

### 6. Split Concepts by Category 🧩

**When**: Concepts exceed 40 items OR file size >40KB
**Impact**: Better organization, easier discovery
**Effort**: 3 hours
**Risk**: Medium (requires categorization)

**Action Items**:
- [ ] Create `.claude/memory/concepts/` directory
- [ ] Create category files:
  - `domain.md` - Core domain concepts
  - `infrastructure.md` - Database, cache, deployment
  - `frontend.md` - UI, state management
  - `backend.md` - API, services
  - `orphaned.md` - Single-reference concepts
- [ ] Create `concepts/_index.md` navigation hub
- [ ] Migrate existing concepts to category files
- [ ] Update `_concepts.md` to be navigation-only
- [ ] Implement orphan cleanup mechanism (optional)

**Orphan Cleanup** (optional):
```markdown
# orphaned.md

> Concepts with only 1 reference. Auto-deleted after 90 days if still orphaned.

| Concept | Orphaned Since | Last File | Auto-Delete |
|---------|----------------|-----------|-------------|
| [[OldHelper]] | 2026-01-01 | utils/old.ts | 2026-04-01 |
```

---

## Ongoing (As Needed)

### 7. Project-Specific Pattern Files 📝

**When**: Encountering domain-specific patterns worth documenting
**Impact**: Capture learnings, prevent bugs
**Effort**: 1-2 hours per pattern file
**Risk**: None

**Examples from saga-new**:
- `llm_patterns.md` - LLM provider patterns, caching, failover
- `react_patterns.md` - Zustand selectors, StrictMode, BlockNote
- `api_patterns.md` - REST conventions, error handling

**Template**:
```markdown
# [Domain] Patterns

> Project-specific patterns for [domain]. Code examples are source of truth.

## Table of Contents

1. [Pattern Category 1](#pattern-category-1)
2. [Pattern Category 2](#pattern-category-2)

---

## Pattern Category 1

### Problem
Describe the problem this pattern solves.

### Solution
```typescript
// CORRECT
const example = "good pattern";

// WRONG
const example = "anti-pattern";
```

### Why It Matters
Explain the impact of using/not using this pattern.
```

**Action Items**:
- [ ] Identify recurring patterns in codebase
- [ ] Create pattern file when 3+ examples of same pattern found
- [ ] Update `system_patterns.md` index with new pattern files

---

### 8. Verification Directory 📋

**When**: Complex integration scenarios need tracking
**Impact**: Document verification decisions
**Effort**: 30 minutes per verification doc
**Risk**: None (optional documentation)

**Action Items**:
- [ ] Create `.claude/verification/` directory
- [ ] Add verification docs as needed:
  - `test-results-summary.md` - Latest test runs
  - `integration-verification.md` - Complex integrations
  - `performance-benchmarks.md` - Performance tracking

**Use Cases**:
- Documenting test results for complex features
- Tracking integration points across systems
- Recording performance baseline/improvements

---

## Implementation Schedule

### Week 1: Quick Wins
**Day 1-2**: Unified post-write hook
- Copy unified-post-write.py
- Archive old hooks
- Update settings.local.json
- Test thoroughly

**Day 3**: SETTINGS-SCHEMA.md
- Copy and adapt schema documentation
- Update references

**Day 4-5**: Split progress tracking
- Create progress/ directory
- Set up templates
- Update navigation

### Week 2: Documentation
**As needed**: Project-specific patterns
- Create pattern files when patterns emerge
- Document learnings from development

### When Scaling: Registry & Concepts Split
**Triggered by**: >500 files or >40 concepts
- Implement domain routing
- Split files
- Migrate entries

---

## Testing Checklist

After implementing unified hook:
- [ ] Edit a source file → verify session-tracker works
- [ ] Edit a state file → verify state-sync works
- [ ] Edit a registry file → verify registry-staleness works
- [ ] Check active_context.md updated correctly
- [ ] Check state/_index.md updated correctly
- [ ] Check _registry.md staleness marked
- [ ] Verify performance improvement (faster hook execution)

---

## Rollback Plan

If unified hook has issues:
1. Restore archived hooks from `.claude/hooks/archive/`
2. Revert `.claude/settings.local.json` to original configuration
3. Remove `unified-post-write.py`
4. File issue in template repository

---

## Success Metrics

| Metric | Before | Target | How to Measure |
|--------|--------|--------|----------------|
| Hook execution time | ~150-300ms | <100ms | Time file edit → table update |
| Registry file size | Growing | <50KB per domain | File size |
| Concepts file size | Growing | <40KB per category | File size |
| Pattern reuse | Ad-hoc | Documented | Count pattern files |
| Developer onboarding | Manual | Self-service | SETTINGS-SCHEMA usage |

---

## Questions Before Implementation

1. **Project size**: How many files will be indexed?
   - <500: Skip registry split
   - >500: Plan registry split

2. **Concept count**: How many concepts expected?
   - <40: Skip concepts split
   - >40: Plan concepts split

3. **Domain specificity**: Are there domain-specific patterns?
   - Yes: Plan pattern files
   - No: Generic patterns sufficient

4. **Integration complexity**: Complex integration points?
   - Yes: Use verification directory
   - No: Skip verification directory

---

## Next Steps

1. Review this document with team
2. Choose quick wins to implement (1-3)
3. Schedule week 1 implementation
4. Monitor metrics
5. Iterate based on results

**Priority order**: Unified hook → Progress split → SETTINGS-SCHEMA → Patterns (as needed)
