# Apollo Evolution Comparison [ARCHIVED]

> ⚠️ **ARCHIVED**: Apollo is a content generation/knowledge base project, NOT a software development project.
> Most patterns below do NOT apply to code projects. Kept for reference only.
> See [REVIEW-apollo-applicability.md](REVIEW-apollo-applicability.md) for assessment.

---

> Additional improvements from apollo text-based knowledgebase implementation

**Date**: 2026-01-23
**Analyzed**: M:\repos\apollo\.claude\

---

## Executive Summary

Apollo represents a **text-based knowledge base** use case and has evolved 12 unique patterns not found in saga-new or the template:

| Improvement | Impact | Complexity | Saga-New |
|-------------|--------|------------|----------|
| **Hybrid Python+LLM architecture** | 60-90x faster, 98% cost reduction | High | ❌ |
| **Skills as subdirectories** | Better organization, 40K+ words docs | Low | ❌ |
| **Templates as subdirectories** | Template packages with examples | Low | ❌ |
| **Tiered template sizes** | Full/Small/Stub output control | Low | ❌ |
| **Separate settings.json** | StatusLine customization | Low | ❌ |
| **Domain-specific WebFetch** | Security, cost control | Low | ❌ |
| **Granular Skill permissions** | Security | Low | ❌ |
| **Command examples directory** | Better documentation | Low | ❌ |
| **Template versioning** | Track template evolution | Low | ❌ |
| **State in separate directory** | Different architecture choice | Low | ✅ (in memory/) |
| **Card-based output** | Consistent structured output | Medium | ❌ |
| **StatusLine configuration** | Custom status bar | Low | ❌ |

**Key Insight**: Apollo has evolved a **two-tier architecture** where Python handles deterministic operations (99% faster) and LLM handles semantic operations only.

---

## 1. Hybrid Python+LLM Architecture ⚡ CRITICAL

### Problem It Solves

LLM-based cataloging was:
- **Slow**: 2-3 minutes for 1,000 files
- **Expensive**: $0.50 per 1,000 files
- **Error-prone**: Prompt variations, manual arithmetic
- **Not resumable**: Manual tracking of progress

### Solution: Two-Phase Hybrid

**Phase 1: Python (Deterministic)**
```bash
uv run apollo catalog "$PATH" --depth L0
```
Python (`src/apollo_core/`) handles:
- File discovery and categorization
- DOC_ID assignment
- Registry management
- State tracking and resume points

**Phase 2: LLM (Semantic)**
Only for L1 triage (optional):
```bash
uv run apollo apply-l1 $SCAN_ID --summaries-file summaries.json
```
LLM generates 1-2 sentence summaries.

### Performance Comparison

| Aspect | Before (LLM) | After (Python) | Improvement |
|--------|--------------|----------------|-------------|
| Discovery | 250+ LLM calls | 0 LLM calls | **99% fewer calls** |
| Time | 2-3 minutes | ~2 seconds | **60-90x faster** |
| Cost | $0.50 / 1000 files | $0.01 / 1000 files | **98% cheaper** |
| Reliability | Manual updates | Deterministic | **100% consistent** |
| Resume | Manual tracking | Automatic | **Eliminates errors** |

### Implementation

**Python Library**: `src/apollo_core/`
```
apollo_core/
├── orchestration.py  # Catalog coordination
├── registry.py       # Registry management
├── documents.py      # DOC file creation
├── state.py          # Scan state tracking
├── integrity.py      # Health checks
└── stream.py         # Batch processing
```

**Commands Using It**:
- `/catalog` - File discovery (Phase 1 complete)
- `/status` - Stats dashboard (Python gathers, LLM presents)

### Benefits

**What Python Does** (Structural, Deterministic):
- ✅ File discovery and categorization
- ✅ Document file creation
- ✅ Registry management
- ✅ State tracking and resume points
- ✅ Integrity audits
- ✅ Statistics aggregation

**What LLM Does** (Semantic, Subjective):
- ✅ L1 triage summaries (understanding content)
- ✅ Domain refinement (if auto-assignment wrong)
- ✅ Dashboard formatting and presentation
- ✅ Recommendations

**Recommendation**: ⚠️ **Context-specific** - Only applicable if building deterministic operations

**Adoption for Template**:
- Not directly applicable (template is for general projects)
- **Pattern**: Offload deterministic work to scripts/tools
- **Learning**: When 99% of operation is deterministic, use appropriate tool

---

## 2. Skills as Subdirectories 📁

### Current Template (single file)
```
.claude/skills/
  tdd-workflow.md
  security-review.md
  performance-analysis.md
```

### Apollo (skill packages)
```
.claude/skills/tactical-mapper/
  README.md                     # Usage guide (510 lines)
  skill.md                      # Core skill definition
  symbol_legend.md              # Symbol reference
  wikilink_patterns.md          # Auto-linking rules
  integration_guide.md          # Integration docs
  export_formats.md             # Export specifications
  map_updates.md                # Multi-round tracking
  examples/
    bridge_ambush_tactical.md
    bridge_ambush_artistic.md
  templates/
    box_drawing_reference.md
    dungeon_patterns.md         # 60+ patterns
    wilderness_patterns.md      # 50+ patterns
    urban_patterns.md           # 40+ patterns
    elevation_patterns.md       # 25+ patterns
```

**Total**: 40,000+ words across 14 comprehensive files

### Benefits

- **Organization**: Related docs grouped together
- **Scalability**: Complex skills don't clutter skills/ root
- **Examples**: Skill includes working examples
- **Versioning**: README tracks skill evolution
- **Templates**: Reusable patterns included

### When to Use

Use subdirectory when skill has:
- **3+ supporting documents**
- **Examples or templates**
- **Integration documentation**
- **10,000+ words total**

### Format

```
.claude/skills/<skill-name>/
  README.md           # Overview, quick start, troubleshooting
  skill.md            # Core agent prompt
  examples/           # Working examples
  templates/          # Reusable patterns
  *.md                # Supporting documentation
```

**Recommendation**: ✅ **High priority** - Better organization for complex skills

---

## 3. Templates as Subdirectories 📦

### Current Template (flat templates)
```
.claude/templates/
  feature.md
  component.md
  test.md
```

### Apollo (template packages)
```
.claude/templates/adventure_analysis/
  README.md                    # Usage guide, quality standards
  l2_summary.md                # Quick analysis template
  master_analysis.md           # Full chapter design
  index.md                     # Navigation hub
  area_card.md                 # Dungeon area template
  area_card_full.md            # Full tier (600 words)
  area_card_small.md           # Small tier (200 words)
  area_card_stub.md            # Stub tier (80 words)
  encounter_card.md            # Combat encounter
  encounter_card_full.md       # Full tier (1,200 words)
  encounter_card_small.md      # Small tier (400 words)
  encounter_card_stub.md       # Stub tier (80 words)
  npc_card.md                  # Character template
  feature_card.md              # Dungeon mechanic
  plot_card.md                 # Plot thread
```

### README.md Structure

```markdown
# Adventure Analysis Templates

## Purpose
Standardized structures for documenting adventure modules...

## Template Files
| Template | File | Use Case | Word Count |
|----------|------|----------|------------|
| **L2 Summary** | l2_summary.md | Quick summary | 1,500 |
| **Master Analysis** | master_analysis.md | Full design | 5,000 |

## Usage Patterns

### L2 Quick Summary
**Command:** `/analyze-adventure DOC_XXX --l2`
**Output:** 2 files, ~5-10 minutes
**Best for:** Triage, planning, overview

### L3 Priority Analysis
**Command:** `/analyze-adventure DOC_XXX`
**Output:** ~10 files, ~15-20 minutes
**Best for:** Session prep, focused study

## Quality Standards
**All cards must:**
- ✓ Answer "why does this exist?"
- ✓ Identify a design pattern
- ✓ Provide reskinning guidance
- ✓ Stay within word count target (±10%)

## Version History
- **v1.2** (2026-01-06): Output controls
- **v1.1** (2026-01-06): L2 support
- **v1.0** (2026-01-05): Initial set
```

### Benefits

- **Documentation**: README explains templates comprehensively
- **Quality Standards**: Checklist for template usage
- **Version Control**: Track template evolution
- **Usage Patterns**: Show common workflows
- **Examples**: Include sample outputs

**Recommendation**: ✅ **Medium priority** - Use for complex template sets

---

## 4. Tiered Template Sizes 📏

### Concept: Output Control

Same content, three detail levels:

| Tier | Word Count | Use Case | Generation Time |
|------|------------|----------|-----------------|
| **Full** | 600-1,200 | Complete reference, archive | 5-10 minutes |
| **Small** | 200-400 | Session prep, quick reference | 2-3 minutes |
| **Stub** | 80-100 | Index entry, minimal | <1 minute |

### Example: Area Card

**area_card_full.md** (600 words):
```markdown
# Area 1: The Ancient Bridge

## Design Purpose
[4-5 sentences explaining why this area exists...]

## Overview
[Full description with sensory details...]

## Connections
[Adjacent areas with detailed notes...]

## Encounter/Contents
[Complete tactical breakdown...]

## Tactical Features
[Full table with all terrain...]

## Design Pattern
[Complete pattern analysis...]

## DM Notes
[Extensive preparation and running guidance...]
```

**area_card_small.md** (200 words):
```markdown
# Area 1: The Ancient Bridge

## Overview
[2-3 sentence description...]

## Key Features
- Bridge (half cover)
- Cage (prisoners)
- Tents (reinforcements)

## Tactical Notes
**Challenge**: 3 visible enemies, 8-12 hidden
**Terrain**: Bridge railings (+2 AC), 60ft gorge below

## DM Notes
[Brief running notes only...]
```

**area_card_stub.md** (80 words):
```markdown
# Area 1: The Ancient Bridge

Stone bridge over 60ft gorge. 3 visible orcs (2 archers, 1 swordsman), 8-12 hidden in tents. Prisoners in cage. Medium difficulty.

**Key Terrain**: Bridge railings (half cover), gorge (6d6 fall)
```

### Usage

Commands support tier selection:
```bash
/analyze-adventure DOC_XXX              # Default: ~8 priority cards (full tier)
/analyze-adventure DOC_XXX --full       # All cards (full tier)
/analyze-adventure DOC_XXX --l2         # Summary only (small tier)
/analyze-adventure DOC_XXX --next 4     # 4 more cards (full tier)
```

### Benefits

- **Cost Control**: Generate only detail needed
- **Time Management**: Quick vs comprehensive
- **Flexibility**: Expand later if needed
- **Consistency**: Same structure, different depth

**Recommendation**: ✅ **High priority** - Excellent pattern for content generation

---

## 5. Separate settings.json 🔧

### Current Template
```
.claude/
  settings.local.json  # Everything
```

### Apollo
```
.claude/
  settings.json        # StatusLine, shared config
  settings.local.json  # Permissions (user-specific)
```

### settings.json
```json
{
  "hooks": {},
  "statusLine": {
    "type": "command",
    "command": "input=$(cat); dir=$(echo \"$input\" | jq -r '.workspace.current_dir'); printf '[%s] ' \"$(date '+%H:%M')\"; basename \"$dir\"; if git -C \"$dir\" rev-parse --git-dir >/dev/null 2>&1; then branch=$(git -C \"$dir\" --no-optional-locks branch --show-current 2>/dev/null || echo 'detached'); printf ' git:('; printf '%s' \"$branch\"; printf ')'; git -C \"$dir\" --no-optional-locks diff --quiet 2>/dev/null || printf ' ✗'; fi"
  }
}
```

**Output**: `[14:23] apollo git:(main) ✗`

### Benefits

- **Shared config**: settings.json committed to repo
- **User config**: settings.local.json in .gitignore
- **Separation**: Project config vs personal permissions
- **StatusLine**: Custom status bar display

**Recommendation**: ⚠️ **Optional** - Useful for custom statusLine

---

## 6. Domain-Specific WebFetch Permissions 🔒

### Current Template
```json
{
  "permissions": {
    "allow": [
      "WebFetch"  // All domains allowed
    ]
  }
}
```

### Apollo
```json
{
  "permissions": {
    "allow": [
      "WebFetch(domain:5e.tools)",
      "WebFetch(domain:raw.githubusercontent.com)"
    ]
  }
}
```

### Benefits

- **Security**: Only whitelisted domains
- **Cost Control**: Prevent accidental expensive fetches
- **Compliance**: Enforce data source policies

**Recommendation**: ✅ **Medium priority** - Good security practice

---

## 7. Granular Skill Permissions 🔐

### Current Template
```json
{
  "permissions": {
    "allow": [
      "Skill(*)"  // All skills allowed
    ]
  }
}
```

### Apollo
```json
{
  "permissions": {
    "allow": [
      "Skill(catalog)",
      "Skill(analyze-adventure)",
      "Skill(generate-encounter)",
      "Skill(generate-adventure)"
    ]
  }
}
```

### Benefits

- **Security**: Only pre-approved skills
- **Predictability**: Clear what can run automatically
- **Safety**: Prevent accidental expensive operations

**Recommendation**: ⚠️ **Optional** - For controlled environments

---

## 8. Command Examples Directory 📚

### Apollo Pattern
```
.claude/commands/
  compare.md
  examples/
    tiered_comparison.md  # Example showing tier usage
```

### tiered_comparison.md
```markdown
# Tiered Generation System - Examples

Shows the same content at three different detail tiers...

## Example 1: Area Card - "The Bridge"

### Full Tier (500 words)
[Complete example...]

### Small Tier (200 words)
[Condensed example...]

### Stub Tier (80 words)
[Minimal example...]
```

### Benefits

- **Learning**: See commands in action
- **Reference**: Copy-paste starting points
- **Quality**: Show expected output

**Recommendation**: ✅ **Medium priority** - Helpful for complex commands

---

## 9. Template Versioning 📋

### Apollo Pattern

Every template includes version history:

```markdown
# Area Card Template

[... template content ...]

## Version History

- **v1.2** (2026-01-06): Output controls
  - Default now generates ~8 priority cards (was all cards)
  - `--full` flag for complete analysis
  - `--next N` flag for incremental expansion
  - Updated usage patterns

- **v1.1** (2026-01-06): Added L2 depth support
  - New `l2_summary.md` template for quick analysis
  - Updated documentation for L2 vs L3 workflows

- **v1.0** (2026-01-05): Initial template set created
  - Master analysis template
  - Area, Encounter, NPC, Feature card templates
```

### Benefits

- **Evolution Tracking**: Understand template changes
- **Migration**: Know what changed between versions
- **Context**: Why templates evolved

**Recommendation**: ⚠️ **Optional** - Useful for long-lived projects

---

## 10. State in Separate Directory 📂

### Saga-New
```
.claude/memory/
  active_context.md
```

### Apollo
```
.claude/state/
  active_context.md
  generation_log.md
```

### Rationale

**Apollo's choice**: State is ephemeral, memory is permanent
- **state/**: Session-specific, can be cleared
- **memory/**: Long-term knowledge, persistent

**Saga-new's choice**: Active context is part of memory
- **memory/**: Everything including session state

### Recommendation

⬜ **Architectural choice** - Both valid, depends on mental model

---

## 11. Card-Based Output Format 🎴

### Pattern: Consistent Structured Output

All analysis outputs use "card" format:

**Structure**:
```markdown
# [Entity Name]

## Design Purpose
Why does this exist? What role does it serve?

## Overview
Brief description (2-3 sentences)

## [Domain-Specific Sections]
Varies by card type

## Design Pattern
What reusable pattern does this demonstrate?

## DM Notes
Practical running guidance
```

### Card Types

| Card Type | Purpose | Sections |
|-----------|---------|----------|
| **Area** | Dungeon room/location | Connections, Encounter, Tactical Features |
| **Encounter** | Combat/social scene | Composition, Tactics, Scaling |
| **NPC** | Named character | Appearance, Voice, Motivations, Triggers |
| **Feature** | Dungeon mechanic | Mechanics, Variations |
| **Plot** | Story thread | Stakes, Development, Resolution |

### Benefits

- **Consistency**: All output follows same structure
- **Scannable**: Predictable format
- **Reusable**: Cards can be mixed/matched
- **Quality**: Required sections enforce thoroughness

**Recommendation**: ✅ **High priority** - Excellent for content generation projects

---

## 12. Active Context Format Evolution 📊

### Apollo's Format

```markdown
# Active Context

## Current Focus
**Active Campaign**: Golden Grin
**Set At**: 2026-01-03

## Completed This Session
| Time | Action | File | Notes |
|------|------|------|------|
| 2026-01-03 11:13 | Modified | mainframe\registry\rpg_campaigns.md | - |
| 2026-01-03 11:15 | Modified | mainframe\_schemas.md | - |

## Decisions Made
| Decision | Rationale | Impact |
|----------|-----------|--------|
| (none yet) | - | - |

## Open Questions
- *(Questions that arose during the session)*

## Next Steps
- *(What to do next)*

## Session Notes
*(Free-form notes about the session)*
- [2026-01-07T09:21:32] Git: Session started on branch apollo-session-20260107-092132
- [2026-01-07 10:38] LLM-Op: Operation started: generate-npc-quick
- [2026-01-07 10:45] LLM-Op: Operation completed: generate-npc-quick (464.5s, success)
```

### Enhancements vs Template

1. **Current Focus** section with campaign context
2. **Completed This Session** as time-stamped log (not task-based)
3. **Decisions Made** table tracking rationale
4. **Open Questions** section
5. **Session Notes** with automated git/operation tracking

### Benefits

- **Campaign Context**: Know what you're working on
- **Decision Log**: Track why choices were made
- **Question Tracking**: Capture unresolved items
- **Automated Logging**: Git operations auto-logged

**Recommendation**: ⚠️ **Context-specific** - Useful for research/analysis projects

---

## Implementation Priorities

### Immediate (Universal Benefit)
1. ✅ **Skills as subdirectories** - Better organization for complex skills
2. ✅ **Templates as subdirectories** - Template packages with READMEs
3. ✅ **Tiered template sizes** - Output control (full/small/stub)
4. ✅ **Card-based output** - Consistent structured output
5. ✅ **Domain-specific WebFetch** - Security

### Medium Priority (Conditional)
6. ⚠️ **Command examples directory** - For complex commands
7. ⚠️ **Template versioning** - For evolving templates
8. ⚠️ **Separate settings.json** - For statusLine customization
9. ⚠️ **Granular Skill permissions** - For controlled environments

### Context-Specific (Not Universal)
10. ⬜ **Hybrid Python+LLM** - Only for deterministic operations
11. ⬜ **Active context format** - Different mental model
12. ⬜ **State directory placement** - Architectural preference

---

## Adoption Checklist

### Skills as Subdirectories

When skill has:
- [ ] 3+ supporting documents
- [ ] Examples or templates
- [ ] Integration documentation
- [ ] 10,000+ words total

**Action**:
1. Create `.claude/skills/<skill-name>/` directory
2. Move `<skill-name>.md` → `<skill-name>/skill.md`
3. Create `README.md` with usage guide
4. Add `examples/` and `templates/` subdirectories as needed

### Templates as Subdirectories

When template set has:
- [ ] 3+ related templates
- [ ] Quality standards to enforce
- [ ] Usage patterns to document
- [ ] Multiple tiers/sizes

**Action**:
1. Create `.claude/templates/<template-set>/` directory
2. Create `README.md` with:
   - Purpose and overview
   - Template files table
   - Usage patterns
   - Quality standards
   - Version history
3. Add tiered versions: `*_full.md`, `*_small.md`, `*_stub.md`

### Tiered Templates

For content generation:
- [ ] Output verbosity matters
- [ ] Cost/time control needed
- [ ] Progressive elaboration workflow

**Action**:
1. Define three tiers:
   - **Full**: Complete reference (original size)
   - **Small**: Quick reference (~33% of full)
   - **Stub**: Minimal entry (~15% of full)
2. Create three versions of each template
3. Add `--tier` flag to generation commands

---

## Cross-Reference with Saga-New

| Pattern | Apollo | Saga-New | Priority |
|---------|--------|----------|----------|
| Unified post-write hook | ❌ | ✅ | High |
| Split registry | ❌ | ✅ | Medium |
| Split concepts | ❌ | ✅ | Medium |
| Split progress | ❌ | ✅ | High |
| Project patterns | ❌ | ✅ | High |
| Skills as subdirs | ✅ | ❌ | High |
| Templates as subdirs | ✅ | ❌ | Medium |
| Tiered templates | ✅ | ❌ | High |
| Hybrid Python+LLM | ✅ | ❌ | Context |
| Card-based output | ✅ | ❌ | High |
| Domain WebFetch | ✅ | ❌ | Medium |
| Granular Skills | ✅ | ❌ | Optional |

---

## Combined Best Practices

**From Saga-New**:
- Unified post-write hook
- Split progress tracking
- Project-specific patterns
- Session rotation limit

**From Apollo**:
- Skills as subdirectories
- Templates as subdirectories
- Tiered template sizes
- Card-based output
- Domain-specific permissions

**Result**: Comprehensive template with best of both

---

## Conclusion

Apollo demonstrates evolution in a **different direction** than saga-new:

**Saga-New Focus**: Code project scalability and performance
**Apollo Focus**: Content generation quality and cost control

**Key Takeaways**:
1. **Offload deterministic work** to appropriate tools (Python, scripts)
2. **Organize complex skills** as subdirectories with comprehensive docs
3. **Template packages** better than single files for complex sets
4. **Tiered output** gives users cost/time control
5. **Card-based structure** ensures consistent quality

**Universal Improvements**:
- Skills/templates as subdirectories (when complex)
- Tiered template sizes (for content generation)
- Card-based output (for structured content)
- Domain-specific permissions (security)

**Context-Specific**:
- Hybrid Python+LLM (only for deterministic operations)
- Active context format (different use case)
