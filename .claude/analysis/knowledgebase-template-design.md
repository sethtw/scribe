# Knowledge Base Template Design

> Combining the best of Saga-New (infrastructure) and Apollo (content patterns) for an optimal knowledge base project template.

**Purpose**: Design document for `claude-knowledgebase-template`
**Date**: 2026-01-23
**Version**: 2.0 (Enhanced with Apollo knowledge management patterns)

---

## Executive Summary

A knowledge base template has different requirements than a code project template:
- **Content generation** over code generation
- **Semantic organization** over technical structure
- **Progressive depth** for token cost management
- **Large skill packages** (40K+ words possible)
- **Hybrid Python+LLM** for deterministic cataloging
- **Living documents** that synthesize knowledge over time
- **Thread/goal tracking** with priority and staleness alerts
- **Visibility controls** for confidential vs public information
- **Session-based updates** that process new information systematically

This document identifies the best patterns from both Saga-New (infrastructure) and Apollo (knowledge management) to create an optimal knowledge base template that can serve professionals in ANY domain.

---

## Domain Mapping: D&D → Professional

Apollo's patterns for D&D campaign management translate directly to professional knowledge work:

| D&D Concept | Professional Equivalent | Example Domains |
|-------------|------------------------|-----------------|
| **Campaign** | Project / Case / Study | Legal cases, research projects, client accounts |
| **Session** | Review / Update / Meeting | Weekly review, client meeting, research session |
| **Quest** | Task / Goal / Objective | Deliverables, milestones, action items |
| **Thread** | Storyline / Track / Stream | Investigation tracks, research threads, workstreams |
| **NPC** | Stakeholder / Contact | Clients, witnesses, collaborators, experts |
| **Foreshadowing** | Risk / Opportunity / Lead | Early indicators, potential issues, future hooks |
| **Campaign Bible** | Project Bible | Living synthesis of all project knowledge |
| **GM-ONLY** | Confidential / Internal | Attorney work product, internal notes, strategy |
| **Player Knowledge** | Client/Public Knowledge | What can be shared externally |
| **Recap** | Summary / Brief | Executive summaries, status reports |

### Example Professional Contexts

| Domain | Campaign | Sessions | NPCs | Threads | Foreshadowing |
|--------|----------|----------|------|---------|---------------|
| **Legal** | Case | Hearings, depositions | Parties, witnesses | Legal theories | Evidence gaps, risks |
| **Research** | Study | Lab sessions | Collaborators, subjects | Hypotheses | Preliminary findings |
| **Consulting** | Engagement | Client meetings | Stakeholders | Workstreams | Risks, opportunities |
| **Medical** | Patient case | Appointments | Specialists, family | Treatment tracks | Symptoms, indicators |
| **Journalism** | Investigation | Interviews | Sources, subjects | Story angles | Tips, leads |
| **Sales** | Account | Calls, demos | Decision makers | Deal stages | Buying signals |

---

## Pattern Sources

### From Saga-New (Infrastructure Excellence)
Production-grade infrastructure patterns that apply to ANY Claude project:

| Pattern | Benefit | Effort |
|---------|---------|--------|
| Unified hooks architecture | 50-70% faster execution | 2hr |
| Split registry by domain | Scales to 1000+ files | 4hr |
| Split concepts by category | Better navigation | 3hr |
| Shared utilities (state_utils.py) | DRY, testable | 1hr |
| Session rotation (MAX_ENTRIES=50) | Prevents bloat | 15min |
| SETTINGS-SCHEMA.md | Self-documenting | 1hr |
| Hooks archive | Rollback safety | 30min |

### From Apollo (Knowledge Management Excellence)
Rich knowledge management patterns discovered from Apollo's actual implementation:

| Pattern | Benefit | Effort |
|---------|---------|--------|
| **Project Bible** (living document) | Synthesized knowledge hub | 4hr |
| **Thread tracking** with types/priorities | Goal/task organization | 3hr |
| **Foreshadowing/Lead tracking** | Risk/opportunity management | 2hr |
| **Stakeholder organization** | Contact management | 2hr |
| **Visibility controls** (Internal/Public) | Confidentiality management | 1hr |
| **Stale alerts** (5+ sessions) | Prevent forgotten threads | 1hr |
| **Session processing workflow** | Systematic updates | 4hr |
| **Hybrid Python+LLM** | Deterministic cataloging | 4hr |
| Progressive depth (L0-L3) | Token cost management | 2hr |
| Tiered templates (full/small/stub) | Verbosity control | 3hr |
| Skills as subdirectories | 40K+ word skill packages | 2hr |
| Concept graph with WikiLinks | Semantic navigation | 3hr |

---

## Apollo Knowledge Management Patterns (Detailed)

These patterns from Apollo's actual implementation are the heart of the KB template.

### 1. Project Bible (Living Document)

The **Project Bible** is a comprehensive, living document that synthesizes all project knowledge. Structure from Apollo's `bible.md`:

```markdown
# [Project Name] Bible

> Living document. Single source of truth for [project] knowledge.

---

## Quick Reference

### Summary
| Field | Value |
|-------|-------|
| Status | Active / On Hold / Completed |
| Started | YYYY-MM-DD |
| Last Updated | YYYY-MM-DD |
| Total Sessions | N |

### Story So Far
[2-3 paragraph narrative summary of the entire project history]

### Current Situation
[What's happening RIGHT NOW - the active context]

### Key Players (Quick Reference)
| Name | Role | Status | Disposition |
|------|------|--------|-------------|
| [[Alice]] | Lead Stakeholder | Active | Supportive |
| [[Bob]] | Technical Contact | On Leave | Neutral |

---

## Overview

### Setting / Context
[Domain-specific context: industry, environment, constraints]

### Key Entities
| Entity | Type | Relevance |
|--------|------|-----------|
| [[Acme Corp]] | Client Organization | Primary |
| [[Project Alpha]] | Related Initiative | High |

### Locations / Venues
| Location | Significance |
|----------|--------------|
| HQ Office | Primary meetings |
| Remote | Async work |

---

## Active Narrative

### Main Objective
[The primary goal of this project]

### Active Threads
| Thread | Priority | Type | Last Update |
|--------|----------|------|-------------|
| [[Thread: Compliance Review]] | Critical | Task | Session 12 |
| [[Thread: Vendor Selection]] | High | Decision | Session 11 |

### Recent Events
| Session | Event | Impact |
|---------|-------|--------|
| 12 | Stakeholder approval received | Unblocks Phase 2 |
| 11 | Technical review completed | 3 issues identified |

---

## Stakeholders

### Active Stakeholders
| Name | Role | Notes |
|------|------|-------|
| [[Alice Chen]] | Sponsor | Final decision maker |

### Organizations
| Org | Relationship | Key Contact |
|-----|--------------|-------------|
| [[Acme Corp]] | Client | Alice Chen |

---

## Knowledge Compendium

### Domain Knowledge
[Project-specific domain knowledge accumulated over time]

### Key Decisions
| Decision | Date | Rationale |
|----------|------|-----------|
| Use vendor X | Session 8 | Cost + integration |

### Lessons Learned
| Lesson | Session | Impact |
|--------|---------|--------|
| Always confirm in writing | 5 | Prevents misalignment |

---

## Internal Section
<!-- CONFIDENTIAL - Not for external sharing -->

### Internal Notes
[Strategy, concerns, sensitive observations]

### Risk Assessment
| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Budget overrun | Medium | High | Weekly tracking |

### Corrections & Revisions
| Item | Original | Corrected | Session |
|------|----------|-----------|---------|
| Start date | Jan 1 | Jan 15 | 3 |

---

## Session Log

| Session | Date | Focus | Key Outcomes |
|---------|------|-------|--------------|
| 12 | 2026-01-20 | Review | Approval received |
| 11 | 2026-01-13 | Technical | Issues identified |
```

**Key Features**:
- **Quick Reference** at top for rapid context loading
- **Narrative summary** synthesizes history into prose
- **WikiLinks** connect to detailed entries
- **Internal section** with confidential information
- **Session log** tracks all update points

### 2. Thread Tracking

Threads are ongoing storylines, goals, tasks, or areas of focus. From Apollo's `threads.md`:

```markdown
# Thread Tracking

> Active and dormant threads. Priorities: Critical > High > Medium > Low.

---

## Stale Thread Alerts ⚠️

> Threads not updated in 5+ sessions need attention.

| Thread | Last Update | Sessions Stale | Recommendation |
|--------|-------------|----------------|----------------|
| [[Thread: Old Initiative]] | Session 5 | 7 | Close or revive |

---

## Critical Priority

### [[Thread: Regulatory Deadline]]
| Field | Value |
|-------|-------|
| Type | Task |
| Priority | Critical |
| Introduced | Session 3 |
| Last Update | Session 12 |
| Visibility | Public |

**What's Known**:
- Deadline: March 15, 2026
- Requirements documented in [[Doc: Compliance Checklist]]
- Assigned to [[Alice Chen]]

**Key Questions**:
- [ ] Final approval from legal?
- [ ] Backup plan if delayed?

**Dependencies**:
- Blocked by: [[Thread: Vendor Selection]]
- Blocks: [[Thread: Launch Planning]]

---

## High Priority

### [[Thread: Vendor Selection]]
| Field | Value |
|-------|-------|
| Type | Decision |
| Priority | High |
| Introduced | Session 8 |
| Last Update | Session 11 |
| Visibility | Internal |

**What's Known**:
- Three vendors evaluated
- Vendor B preferred on cost
- Vendor A preferred on features

**Key Questions**:
- [ ] Final budget confirmed?
- [ ] Reference checks complete?

---

## Medium Priority
[Similar structure for medium priority threads]

---

## Low Priority / Dormant
[Threads that are on hold or background]

---

## Completed Threads

| Thread | Completed | Outcome | Sessions Active |
|--------|-----------|---------|-----------------|
| [[Thread: Initial Assessment]] | Session 6 | Success | 1-6 |

---

## Thread Health

| Metric | Value |
|--------|-------|
| Total Active | 15 |
| Critical | 2 |
| High | 5 |
| Medium | 6 |
| Low/Dormant | 2 |
| Stale (5+ sessions) | 1 |
| Completed | 8 |
```

**Thread Types**:
| Type | Description | Example |
|------|-------------|---------|
| **Task** | Concrete deliverable | "Complete compliance review" |
| **Decision** | Choice to be made | "Vendor selection" |
| **Investigation** | Information gathering | "Root cause analysis" |
| **Risk** | Potential issue to monitor | "Budget overrun risk" |
| **Opportunity** | Potential benefit to pursue | "Partnership opportunity" |
| **Relationship** | Stakeholder management | "Executive alignment" |

**Priority Levels**:
| Priority | Definition | Update Frequency |
|----------|------------|------------------|
| **Critical** | Blocks major progress | Every session |
| **High** | Important for near-term goals | Every 2 sessions |
| **Medium** | Contributes to objectives | Every 3-4 sessions |
| **Low/Dormant** | Background or paused | As relevant |

**Staleness Rules**:
- Flag threads not updated in 5+ sessions
- Auto-recommend: close, revive, or demote priority

### 3. Foreshadowing / Lead Tracking

Track early indicators, risks, opportunities, and planted seeds. From Apollo's `foreshadowing.md`:

```markdown
# Leads & Indicators

> Track early signals before they become significant.

---

## Active Leads
<!-- CONFIDENTIAL - Internal tracking only -->

| Lead | First Noted | Category | Potential Impact | Notes |
|------|-------------|----------|------------------|-------|
| Stakeholder mentioned budget concerns | Session 8 | Risk | High | Watch for scope discussions |
| Competitor launched similar product | Session 10 | Threat | Medium | Monitor market response |
| Client asked about Phase 2 | Session 11 | Opportunity | High | Prepare proposal |

---

## Materialized Leads

> Leads that have become significant events.

| Lead | First Noted | Materialized | Gap | Outcome |
|------|-------------|--------------|-----|---------|
| Budget concerns | Session 8 | Session 12 | 4 | Scope reduced |
| Technical debt risk | Session 3 | Session 7 | 4 | Sprint allocated |

---

## Lead Categories

| Category | Active | Materialized | Description |
|----------|--------|--------------|-------------|
| **Risks** | 5 | 3 | Potential negative outcomes |
| **Opportunities** | 3 | 2 | Potential positive outcomes |
| **Stakeholder Signals** | 4 | 1 | Behavioral indicators |
| **Market/External** | 2 | 1 | External factors |
| **Technical** | 3 | 2 | Technical indicators |

---

## Statistics

| Metric | Value |
|--------|-------|
| Active Leads | 17 |
| Materialized | 9 |
| Average Gap (sessions) | 3.5 |
| Hit Rate | 53% |
```

**Benefits**:
- Tracks weak signals before they become crises
- Creates institutional memory of early warnings
- Measures predictive accuracy over time

### 4. Stakeholder Organization

Track people involved in the project. From Apollo's `npcs.md`:

```markdown
# Stakeholders

> All people involved in [project]. Organized by relationship.

---

## Quick Reference

| Category | Count |
|----------|-------|
| Active | 12 |
| Allies | 5 |
| Neutral | 4 |
| Challenging | 2 |
| Inactive | 3 |

---

## Allies

### [[Alice Chen]]
| Field | Value |
|-------|-------|
| Role | Executive Sponsor |
| Organization | [[Acme Corp]] |
| Disposition | Supportive |
| Status | Active |
| Last Contact | Session 12 |

**Background**:
VP of Operations at Acme Corp. Championed this initiative from the start.

**What They Know**:
- Full project scope
- Budget details
- Timeline constraints

**Key Quotes**:
> "This project is my top priority for Q1." - Session 5

**Influence**: Final budget approval, executive escalation

---

## Neutral

### [[Bob Martinez]]
| Field | Value |
|-------|-------|
| Role | Technical Lead |
| Organization | [[Acme Corp]] |
| Disposition | Neutral |
| Status | Active |
| Last Contact | Session 11 |

**Background**:
Senior engineer. Initially skeptical but becoming supportive.

**What They Know**:
- Technical requirements
- Integration constraints

**Concerns**:
- Worried about timeline
- Prefers proven technologies

---

## Challenging

### [[Carol Wong]]
| Field | Value |
|-------|-------|
| Role | Finance Director |
| Organization | [[Acme Corp]] |
| Disposition | Skeptical |
| Status | Active |
| Last Contact | Session 10 |

**Background**:
Controls budget approval. Historically conservative on new initiatives.

**Key Concerns**:
- ROI timeline
- Resource allocation

**Strategy** (CONFIDENTIAL):
- Provide weekly cost reports
- Highlight quick wins early

---

## Stakeholder Map

```
                    HIGH INFLUENCE
                         │
    ┌────────────────────┼────────────────────┐
    │  Carol (Skeptical) │ Alice (Supportive) │
    │                    │                    │
LOW ├────────────────────┼────────────────────┤ HIGH
SUPPORT                  │                    SUPPORT
    │                    │                    │
    │                    │ Bob (Neutral)      │
    └────────────────────┼────────────────────┘
                         │
                    LOW INFLUENCE
```
```

### 5. Session Processing Workflow

Systematic process for incorporating new information. From Apollo's `session.md`:

```markdown
## Session Processing Workflow

After each session/meeting/review, process systematically:

### Phase 1: Intake (Python/Deterministic)
```
1. Create session record
2. Log date, attendees, duration
3. Create raw notes file
4. Update session counter
```

### Phase 2: Extract (LLM)
```
1. Identify key events and decisions
2. Extract new stakeholder information
3. Identify thread updates
4. Note any leads/foreshadowing
5. Flag action items
```

### Phase 3: Update (LLM)
```
1. Update relevant threads (What's Known, Key Questions)
2. Update stakeholder entries (Last Contact, new info)
3. Add new leads to tracking
4. Update Project Bible sections as needed
```

### Phase 4: Synthesize (LLM)
```
1. Update Bible "Current Situation"
2. Add entry to Session Log
3. Generate session summary/recap
4. Flag stale threads (5+ sessions)
```

### Phase 5: Finalize (Python/Deterministic)
```
1. Update all timestamps
2. Increment counters
3. Archive raw notes
4. Generate alerts (stale threads, overdue items)
```
```

**Hybrid Python+LLM Architecture**:
- **Python handles**: File creation, counter updates, timestamp management, archiving, alerts
- **LLM handles**: Content extraction, synthesis, relationship identification, summary generation

---

## Combined Architecture

### Directory Structure

```
.claude/
├── CLAUDE.md                    # Project instructions
├── SETTINGS-SCHEMA.md           # Settings documentation (from saga-new)
├── settings.local.json          # Permissions + hooks
│
├── memory/
│   ├── _index.md                # Navigation hub
│   ├── _schemas.md              # L0-L3 depth definitions
│   ├── _registry.md             # Document catalog (navigation only)
│   ├── _concepts.md             # Concept graph index
│   │
│   ├── registry/                # Split registry (from saga-new)
│   │   ├── _index.md            # Registry navigation
│   │   ├── articles.md          # Knowledge articles
│   │   ├── references.md        # External references
│   │   ├── templates.md         # Content templates
│   │   └── media.md             # Images, diagrams
│   │
│   ├── concepts/                # Split concepts (from saga-new)
│   │   ├── _index.md            # Concept navigation
│   │   ├── domain.md            # Core domain concepts
│   │   ├── entities.md          # Named entities (people, orgs, places)
│   │   ├── relationships.md     # Concept relationships
│   │   └── orphaned.md          # Single-reference cleanup
│   │
│   ├── active_context.md        # Current session
│   ├── project_brief.md         # KB overview
│   ├── product_context.md       # Business context
│   ├── progress.md              # Roadmap
│   └── system_patterns.md       # Pattern index
│
├── hooks/                       # Hybrid Python+LLM (from apollo)
│   ├── unified-post-write.py    # Consolidated hooks (from saga-new)
│   ├── session-history.py       # Session archival
│   ├── session-processor.py     # Session processing workflow (NEW)
│   ├── staleness-checker.py     # Thread staleness alerts (NEW)
│   ├── todo-context-sync.py     # Todo tracking
│   ├── command-tracker.py       # Command metrics
│   ├── state_utils.py           # Shared utilities (from saga-new)
│   ├── kb_utils.py              # KB-specific utilities (NEW)
│   └── archive/                 # Old hooks backup (from saga-new)
│
├── skills/                      # Skills as subdirectories (from apollo)
│   ├── knowledge-extraction/    # Large skill package
│   │   ├── SKILL.md             # Root definition
│   │   ├── strategies.md        # Extraction strategies
│   │   ├── output-formats.md    # Format specifications
│   │   └── examples/            # Example outputs
│   │
│   ├── concept-mapping/         # Concept graph skill
│   │   ├── SKILL.md
│   │   └── linking-rules.md
│   │
│   ├── session-analysis/        # Session processing skill (NEW)
│   │   ├── SKILL.md
│   │   ├── extraction-patterns.md
│   │   └── synthesis-guidelines.md
│   │
│   └── content-generation/      # Content creation skill
│       ├── SKILL.md
│       ├── card-templates/      # Card-based output (from apollo)
│       └── tiered-templates/    # Tiered templates (from apollo)
│
├── templates/                   # Content templates (from apollo)
│   ├── project/                 # Project management templates (NEW)
│   │   ├── bible.md             # Project Bible template
│   │   ├── threads.md           # Thread tracking template
│   │   ├── leads.md             # Lead/foreshadowing template
│   │   └── stakeholders.md      # Stakeholder tracking template
│   │
│   ├── session/                 # Session templates (NEW)
│   │   ├── raw-notes.md         # Raw session notes
│   │   ├── summary.md           # Session summary
│   │   └── recap.md             # Narrative recap
│   │
│   ├── article-full.md          # Full article template
│   ├── article-small.md         # Condensed article
│   ├── article-stub.md          # Placeholder
│   └── stakeholder-card.md      # Stakeholder profile card
│
├── commands/                    # KB-specific commands
│   ├── initialize.md            # Comprehensive KB init
│   ├── index.md                 # Catalog scanning
│   ├── deep.md                  # Depth promotion
│   ├── project.md               # Project management (NEW)
│   ├── session.md               # Session processing (NEW)
│   ├── extract.md               # Knowledge extraction
│   ├── link.md                  # Concept linking
│   ├── export.md                # KB export
│   └── validate.md              # Consistency checking
│
├── agents/                      # Specialized agents
│   ├── kb-indexer/              # L0 discovery (haiku)
│   ├── kb-analyzer/             # L2/L3 analysis (sonnet)
│   ├── session-analyst/         # Session processing (sonnet) (NEW)
│   ├── concept-extractor/       # Concept graph (sonnet)
│   └── content-generator/       # Content creation (sonnet/opus)
│
├── rules/                       # KB standards
│   ├── content.md               # Content formatting
│   ├── concepts.md              # Concept naming
│   ├── confidentiality.md       # Visibility rules (NEW)
│   └── references.md            # Citation standards
│
└── state/                       # Long operation tracking
    ├── _index.md                # State overview
    ├── index_state.md           # Large indexing jobs
    ├── session_state.md         # Session processing progress (NEW)
    ├── analysis_state.md        # Multi-phase analysis
    └── export_state.md          # Export progress

# Project Content Directory (User's Knowledge Base)
mainframe/                       # Or content/, kb/, docs/ - user configurable
├── _index.md                    # Project navigation
│
├── projects/                    # Per-project organization (from apollo)
│   └── [project-name]/          # Each project gets a directory
│       ├── _index.md            # Project overview
│       ├── bible.md             # Project Bible (living document)
│       ├── threads.md           # Thread tracking
│       ├── leads.md             # Lead/foreshadowing tracking
│       ├── stakeholders.md      # Stakeholder profiles
│       ├── sessions/            # Session records
│       │   ├── _index.md        # Session history
│       │   ├── 001-YYYY-MM-DD/  # Per-session directory
│       │   │   ├── raw.md       # Raw notes
│       │   │   ├── summary.md   # Processed summary
│       │   │   └── recap.md     # Narrative recap
│       │   └── ...
│       └── artifacts/           # Project-specific documents
│           ├── decisions/       # Key decision records
│           ├── references/      # External references
│           └── exports/         # Generated reports
│
├── concepts/                    # Global concept library
│   ├── _index.md                # Concept navigation
│   ├── people/                  # Named individuals
│   ├── organizations/           # Companies, groups
│   ├── places/                  # Locations
│   └── topics/                  # Domain concepts
│
└── references/                  # Global reference library
    ├── _index.md                # Reference navigation
    └── [categorized refs]       # By topic or type
```

---

## Key Integration Points

### 1. Unified Hooks + Hybrid Python+LLM

**From Saga-New**: Unified hooks architecture with ThreadPoolExecutor
**From Apollo**: Hybrid pattern - Python handles deterministic work

**Combined Approach**:
```python
# unified-kb-hook.py
from concurrent.futures import ThreadPoolExecutor
from kb_utils import (
    update_concept_graph,
    check_orphaned_concepts,
    update_depth_metrics,
)
from state_utils import (
    find_project_root,
    add_table_row,
    increment_counter,
)

def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [
            executor.submit(track_session),      # From saga-new
            executor.submit(sync_state),         # From saga-new
            executor.submit(mark_stale),         # From saga-new
            executor.submit(update_kb_metrics),  # NEW: KB-specific
        ]
```

**Benefits**:
- Parallel execution (50-70% faster)
- Deterministic KB operations in Python
- LLM only for semantic work

### 2. Split Registry + Domain Organization

**From Saga-New**: Split registry by code domain (backend, frontend, tests)
**From Apollo**: Content-oriented organization

**KB Adaptation**:
```
registry/
├── _index.md           # Stats: 500 articles, 200 refs, 50 media
├── articles.md         # Knowledge articles (DOC_001-DOC_499)
├── references.md       # External sources (DOC_500-DOC_699)
├── templates.md        # Content templates (DOC_700-DOC_799)
├── media.md            # Images, diagrams (DOC_800-DOC_899)
└── archive.md          # Deprecated content (DOC_900+)
```

**Routing Logic**:
```python
def get_kb_domain(file_path: str) -> str:
    if "/articles/" in file_path:
        return "articles.md"
    if "/references/" in file_path or file_path.endswith(".bib"):
        return "references.md"
    if "/templates/" in file_path:
        return "templates.md"
    if file_path.endswith((".png", ".jpg", ".svg", ".dia")):
        return "media.md"
    return "articles.md"  # Default
```

### 3. Progressive Depth + Cost Management

**From Template**: L0-L3 depth schema
**From Saga-New**: Auto-promotion via hooks

**Combined Schema**:
```markdown
## Depth Definitions

| Depth | Tokens | Trigger | Content |
|-------|--------|---------|---------|
| L0 | ~10 | Initial scan | Path, type, size |
| L1 | ~50 | 3+ references | + summary, keywords |
| L2 | ~200 | Active work | + concepts, relationships |
| L3 | ~500+ | Deep analysis | + full content, citations |

## Auto-Promotion Rules

| Trigger | Action |
|---------|--------|
| File modified | L0 → L1 (via hooks) |
| Referenced 5+ times | L1 → L2 (via hooks) |
| User runs /deep | Any → L3 (manual) |
| Stale 90 days | L3 → L2 (demotion) |
```

**Hook Integration**:
```python
# In unified-kb-hook.py
def check_promotion(file_path: str, registry_entry: dict):
    ref_count = registry_entry.get("references", 0)
    current_depth = registry_entry.get("depth", "L0")

    if current_depth == "L0" and ref_count >= 3:
        promote_to_l1(file_path)
    elif current_depth == "L1" and ref_count >= 5:
        flag_for_l2_promotion(file_path)  # Manual via /deep
```

### 4. Skills as Subdirectories + Tiered Templates

**From Apollo**: Large skill packages (40K+ words), tiered output
**From Saga-New**: Clean directory organization

**Knowledge Extraction Skill**:
```
skills/knowledge-extraction/
├── SKILL.md                 # 500-line root definition
│   ---
│   name: knowledge-extraction
│   description: Extract structured knowledge from unstructured content
│   model: sonnet
│   tools: Read, Write, WebFetch, Grep
│   ---
│
├── strategies.md            # 2000+ lines of extraction strategies
│   - Entity extraction
│   - Relationship mapping
│   - Citation handling
│   - Cross-reference detection
│
├── output-formats.md        # Output specifications
│   - Full article (1500+ words)
│   - Small article (300-500 words)
│   - Stub article (50-100 words)
│   - Entity card (structured data)
│
└── examples/                # Concrete examples
    ├── full-article.md      # Example full extraction
    ├── small-article.md     # Example condensed
    └── entity-card.md       # Example card output
```

### 5. Concept Graph + WikiLinks

**From Template**: `_concepts.md` with WikiLinks
**From Saga-New**: Split concepts by category, orphan tracking

**Combined Concept Architecture**:
```markdown
# concepts/_index.md

## Stats
| Metric | Count |
|--------|-------|
| Total Concepts | 150 |
| Domain Concepts | 45 |
| Entity Concepts | 80 |
| Orphaned | 12 |

## Categories
| Category | File | Count |
|----------|------|-------|
| Domain | [domain.md](domain.md) | 45 |
| Entities | [entities.md](entities.md) | 80 |
| Relationships | [relationships.md](relationships.md) | 13 |
| Orphaned | [orphaned.md](orphaned.md) | 12 |
```

```markdown
# concepts/domain.md

| Concept | References | Related | Depth |
|---------|------------|---------|-------|
| [[Campaign]] | 50 | [[Session]], [[Character]] | L3 |
| [[Session]] | 35 | [[Campaign]], [[Event]] | L2 |
| [[Character]] | 120 | [[Campaign]], [[Faction]] | L3 |
```

**Orphan Cleanup** (from Saga-New pattern):
```markdown
# concepts/orphaned.md

> Concepts with 1 reference. Auto-archive after 90 days.

| Concept | Orphaned Since | Source | Auto-Archive |
|---------|----------------|--------|--------------|
| [[OldTerm]] | 2026-01-01 | article-42.md | 2026-04-01 |
```

---

## KB-Specific Commands

### /project - Project Management (NEW)

```markdown
# commands/project.md

## Purpose
Create and manage projects with living document structure.

## Usage
/project new <name> [--domain legal|research|consulting|custom]
/project status [<name>]
/project threads [--stale] [--priority critical|high|medium|low]
/project bible [--update|--export]

## Subcommands

### /project new
Creates a new project with full structure:
- _index.md (project overview)
- bible.md (living document from template)
- threads.md (thread tracking)
- leads.md (foreshadowing/risk tracking)
- stakeholders.md (contact management)
- sessions/ directory

### /project status
Shows project health dashboard:
- Active threads by priority
- Stale thread alerts
- Recent sessions
- Open leads

### /project threads --stale
Lists threads not updated in 5+ sessions with recommendations.

### /project bible --update
Updates the Project Bible's "Current Situation" and "Story So Far" sections
based on recent session data.

## Domain Templates
| Domain | Terminology |
|--------|-------------|
| legal | Case, Hearing, Party, Motion |
| research | Study, Session, Subject, Hypothesis |
| consulting | Engagement, Meeting, Stakeholder, Deliverable |
| custom | Project, Session, Contact, Task |

## Skill Activation
- session-analysis (for bible updates)
- concept-mapping (for stakeholder linking)
```

### /session - Session Processing (NEW)

```markdown
# commands/session.md

## Purpose
Process a session/meeting/review and update all project documents.

## Usage
/session process <project> [--transcript <file>] [--date YYYY-MM-DD]
/session recap <project> [--session <number>]
/session summary <project> [--last <n>]

## Workflow (Hybrid Python+LLM)

### Phase 1: Intake (Python)
- Create session directory (NNN-YYYY-MM-DD/)
- Copy/create raw notes file
- Update session counter

### Phase 2: Extract (LLM - sonnet)
- Identify key events and decisions
- Extract new stakeholder information
- Identify thread updates
- Note any leads/foreshadowing
- Flag action items

### Phase 3: Update (LLM - sonnet)
- Update threads.md (What's Known, Key Questions)
- Update stakeholders.md (Last Contact, new info)
- Add new leads to leads.md
- Create session summary

### Phase 4: Synthesize (LLM - sonnet)
- Update bible.md "Current Situation"
- Add entry to Session Log
- Generate narrative recap

### Phase 5: Finalize (Python)
- Update all timestamps
- Increment counters
- Check for stale threads (5+ sessions)
- Generate alerts

## Output Files
- sessions/NNN-YYYY-MM-DD/raw.md
- sessions/NNN-YYYY-MM-DD/summary.md
- sessions/NNN-YYYY-MM-DD/recap.md

## Skill Activation
- session-analysis (primary)
- knowledge-extraction (for content)
- concept-mapping (for relationships)

## Transcript Preprocessing
For messy transcripts (voice recordings, chat logs):
1. Normalize formatting
2. Identify speakers
3. Flag unclear sections
4. Extract timestamps if available
```

### /extract - Knowledge Extraction

```markdown
# commands/extract.md

## Purpose
Extract structured knowledge from unstructured content.

## Usage
/extract <source> [--format full|small|stub] [--concepts]
/extract --stakeholder <name> [--from <source>]

## Process
1. **Analyze** source content (sonnet)
2. **Extract** entities and relationships
3. **Generate** output in specified format
4. **Update** concept graph if --concepts
5. **Register** in appropriate registry domain

## Output Formats
- **full**: Complete article with all details (1500+ words)
- **small**: Condensed summary (300-500 words)
- **stub**: Placeholder for future expansion (50-100 words)
- **stakeholder**: Stakeholder profile card

## Skill Activation
- knowledge-extraction (primary)
- concept-mapping (if --concepts)
```

### /link - Concept Linking

```markdown
# commands/link.md

## Purpose
Create or validate relationships between concepts.

## Usage
/link <concept1> <concept2> [--type <relationship>]
/link --validate  # Check graph consistency
/link --orphans   # List orphaned concepts
/link --stale     # List concepts not updated in 5+ sessions

## Relationship Types
- related_to (default)
- is_a (inheritance)
- has_a (composition)
- references (citation)
- works_with (professional relationship)
- reports_to (organizational)
```

### /export - Knowledge Export

```markdown
# commands/export.md

## Purpose
Export knowledge base to external format.

## Usage
/export [--format md|json|html|brief] [--depth L0|L1|L2|L3] [--domain <name>]
/export --project <name> [--exclude-internal]
/export --bible <project> [--client-safe]

## Formats
- **md**: Markdown files with WikiLinks preserved
- **json**: Structured JSON with relationships
- **html**: Static site with navigation
- **brief**: Executive summary format

## Visibility Controls
- `--exclude-internal`: Strip all CONFIDENTIAL/Internal sections
- `--client-safe`: Produce client-shareable version

## State Tracking
Long exports use state/export_state.md for resumability.
```

### /validate - Consistency Checking (NEW)

```markdown
# commands/validate.md

## Purpose
Check knowledge base for consistency issues.

## Usage
/validate [--fix]
/validate --threads [--project <name>]
/validate --concepts
/validate --links

## Checks

### Thread Validation
- Stale threads (5+ sessions without update)
- Orphaned threads (no dependencies or dependents)
- Missing fields (type, priority, visibility)
- Invalid references

### Concept Validation
- Orphaned concepts (single reference)
- Broken WikiLinks
- Duplicate concepts
- Missing relationships

### Cross-Reference Validation
- Stakeholders mentioned but not profiled
- Threads referenced but not defined
- Sessions missing from log

## Output
Validation report with:
- Issue count by severity
- Specific issues with locations
- Auto-fix suggestions (if --fix)
```

---

## Security Configuration

### Domain-Specific WebFetch (from Apollo)

```json
{
  "permissions": {
    "allow": [
      "WebFetch(domain:en.wikipedia.org)",
      "WebFetch(domain:docs.example.com)",
      "WebFetch(domain:api.example.com)"
    ],
    "deny": [
      "WebFetch"  // Block all other domains
    ]
  }
}
```

### Granular Skill Permissions

```json
{
  "permissions": {
    "allow": [
      "Skill(knowledge-extraction)",
      "Skill(concept-mapping)",
      "Skill(content-generation)"
    ]
  }
}
```

---

## Implementation Roadmap

### Phase 1: Infrastructure Foundation (Week 1)
**From Saga-New** - Production-grade infrastructure:
- [ ] Unified hooks architecture (50-70% faster)
- [ ] Shared utilities (state_utils.py)
- [ ] Split registry structure
- [ ] Session rotation limit
- [ ] SETTINGS-SCHEMA.md
- [ ] Hooks archive directory

### Phase 2: Project Management Core (Week 2)
**From Apollo** - The heart of knowledge management:
- [ ] Project Bible template (bible.md)
- [ ] Thread tracking template (threads.md)
- [ ] Lead/foreshadowing template (leads.md)
- [ ] Stakeholder template (stakeholders.md)
- [ ] `/project new` command
- [ ] Domain templates (legal, research, consulting, custom)

### Phase 3: Session Processing (Week 3)
**From Apollo** - Systematic knowledge updates:
- [ ] Session processing workflow
- [ ] Hybrid Python+LLM architecture
- [ ] `/session process` command
- [ ] Session summary/recap generation
- [ ] Stale thread detection (5+ sessions)
- [ ] Thread health metrics

### Phase 4: Knowledge Organization (Week 4)
**Combined patterns** - Scalable organization:
- [ ] Progressive depth schema (_schemas.md)
- [ ] Concept graph structure (_concepts.md)
- [ ] KB-specific utilities (kb_utils.py)
- [ ] WikiLink processing
- [ ] Basic commands (initialize, index, deep)

### Phase 5: Content Patterns (Week 5)
**From Apollo** - Content generation:
- [ ] Tiered templates (full/small/stub)
- [ ] Skills as subdirectories
- [ ] Stakeholder card templates
- [ ] `/extract` command
- [ ] Visibility controls (Internal/Public)

### Phase 6: Advanced Features (Week 6)
**Combined patterns** - Polish and validation:
- [ ] Concept linking (`/link` command)
- [ ] Export functionality (`/export` command)
- [ ] Validation (`/validate` command)
- [ ] Orphan cleanup automation
- [ ] Client-safe exports

---

## Differences from Code Template

| Aspect | Code Template | KB Template |
|--------|---------------|-------------|
| Registry domains | backend, frontend, tests | articles, references, media |
| Concept focus | Technical (functions, classes) | Semantic (entities, relationships) |
| Skill size | 200-500 lines | 500-5000+ lines |
| Output format | Code files | Structured content |
| Templates | None needed | Tiered (full/small/stub) |
| WebFetch | Unrestricted | Domain-specific |
| Primary model | sonnet | sonnet/opus for extraction |

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Hook execution | <100ms | Time per file edit |
| Registry lookup | <50ms | Time to find entry |
| Concept graph queries | <100ms | Time for relationship lookup |
| L0 → L1 promotion | Automatic | Via hooks |
| Orphan cleanup | Weekly | Via /link --orphans |
| Export resumability | 100% | Via state files |

---

## Files to Create

### New for KB Template (Apollo Knowledge Management)
**Project Management Templates:**
1. `templates/project/bible.md` - Project Bible living document
2. `templates/project/threads.md` - Thread tracking structure
3. `templates/project/leads.md` - Lead/foreshadowing tracking
4. `templates/project/stakeholders.md` - Stakeholder profiles

**Session Processing:**
5. `templates/session/raw-notes.md` - Raw session notes
6. `templates/session/summary.md` - Session summary
7. `templates/session/recap.md` - Narrative recap

**Commands:**
8. `commands/project.md` - Project management
9. `commands/session.md` - Session processing
10. `commands/extract.md` - Knowledge extraction
11. `commands/link.md` - Concept linking
12. `commands/export.md` - KB export
13. `commands/validate.md` - Consistency checking

**Hooks:**
14. `hooks/session-processor.py` - Session processing workflow
15. `hooks/staleness-checker.py` - Thread staleness alerts
16. `hooks/kb_utils.py` - KB-specific utilities

**Skills:**
17. `skills/knowledge-extraction/` - Full skill package
18. `skills/concept-mapping/` - Concept graph skill
19. `skills/session-analysis/` - Session processing skill

**Agents:**
20. `agents/session-analyst/` - Session processing agent

**Rules:**
21. `rules/content.md` - Content standards
22. `rules/concepts.md` - Concept naming rules
23. `rules/confidentiality.md` - Visibility rules

**Content Templates:**
24. `templates/article-full.md` - Full article template
25. `templates/article-small.md` - Condensed article
26. `templates/article-stub.md` - Placeholder
27. `templates/stakeholder-card.md` - Stakeholder profile card

### Copy from Saga-New (Infrastructure)
1. `unified-post-write.py` (adapt routing)
2. `state_utils.py` (use as-is)
3. `session-history.py` (adapt metrics)
4. `SETTINGS-SCHEMA.md` (adapt for KB)
5. Split registry structure (adapt domains to articles/references/media)
6. Split concepts structure (adapt to people/organizations/places/topics)

### Adapt from Current Template
1. `_schemas.md` (add KB-specific depths)
2. `_concepts.md` (add relationship types)
3. `commands/initialize.md` (add KB phases, project creation)
4. `commands/deep.md` (add concept extraction)

---

## Conclusion

The `claude-knowledgebase-template` combines the best of both worlds:

### Infrastructure Excellence (from Saga-New)
- **50-70% faster hooks** via unified architecture
- **Scalable split architecture** for registries and concepts
- **Production-grade state management** for long operations
- **Session rotation** to prevent context bloat
- **Self-documenting** via SETTINGS-SCHEMA.md

### Knowledge Management Excellence (from Apollo)
- **Project Bible**: Living document that synthesizes all knowledge
- **Thread tracking**: Goals, tasks, and storylines with priorities and staleness alerts
- **Lead tracking**: Early indicators, risks, and opportunities
- **Stakeholder management**: Contact profiles with relationship mapping
- **Session processing**: Systematic workflow for incorporating new information
- **Visibility controls**: Internal vs public content separation
- **Hybrid Python+LLM**: Deterministic operations for reliability, LLM for semantic work

### Professional Domain Flexibility
The system generalizes D&D campaign management to ANY professional context:
- **Legal**: Cases, hearings, parties, evidence threads
- **Research**: Studies, sessions, subjects, hypotheses
- **Consulting**: Engagements, meetings, stakeholders, deliverables
- **Medical**: Patient cases, appointments, specialists, treatment tracks
- **Sales**: Accounts, demos, decision makers, deal stages
- **Custom**: Configurable terminology for any domain

### Result
A knowledge base template that:
1. **Scales efficiently** with 50-70% faster operations
2. **Organizes semantically** with rich concept graphs
3. **Tracks systematically** with threads, leads, and stakeholders
4. **Updates methodically** with session processing workflows
5. **Protects confidentiality** with visibility controls
6. **Alerts proactively** with staleness and validation checks
7. **Adapts flexibly** to any professional domain

This is not just a document organizer—it's a **professional knowledge management system** that captures institutional memory, tracks complex multi-threaded work, and synthesizes information into actionable knowledge.

---

## Related Documents

- [saga-evolution-comparison.md](saga-evolution-comparison.md) - Saga-New infrastructure patterns
- [REVIEW-apollo-applicability.md](REVIEW-apollo-applicability.md) - Apollo pattern assessment
- [recommended-improvements.md](recommended-improvements.md) - Code template implementation guide

## Source Files (Apollo Implementation)
The patterns in this document were extracted from Apollo's actual implementation:
- `M:\repos\apollo\mainframe\concepts\campaigns\goldengrin\bible.md` - Project Bible pattern
- `M:\repos\apollo\mainframe\concepts\campaigns\goldengrin\threads.md` - Thread tracking pattern
- `M:\repos\apollo\mainframe\concepts\campaigns\goldengrin\foreshadowing.md` - Lead tracking pattern
- `M:\repos\apollo\mainframe\concepts\campaigns\goldengrin\npcs.md` - Stakeholder pattern
- `M:\repos\apollo\.claude\commands\session.md` - Session processing workflow
- `M:\repos\apollo\.claude\commands\campaign.md` - Campaign/project management
