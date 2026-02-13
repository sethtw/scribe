# Analysis Documentation

> Improvements for Claude project templates based on evolved projects

## Document Index

| Document | Purpose | Target Template |
|----------|---------|-----------------|
| [saga-evolution-comparison.md](saga-evolution-comparison.md) | Infrastructure patterns | Both |
| [knowledgebase-template-design.md](knowledgebase-template-design.md) | KB template design | **KB Template** |
| [REVIEW-apollo-applicability.md](REVIEW-apollo-applicability.md) | Apollo assessment | Code Template |
| [recommended-improvements.md](recommended-improvements.md) | Implementation guide | Code Template |
| [apollo-evolution-comparison-ARCHIVED.md](apollo-evolution-comparison-ARCHIVED.md) | Archived reference | N/A |

---

## Documents in This Directory

### [knowledgebase-template-design.md](knowledgebase-template-design.md) ⭐ NEW
**Design document** for `claude-knowledgebase-template`

**Purpose**: Combines best patterns from Saga-New (infrastructure) and Apollo (content) for an optimal knowledge base template.

**Key Sections**:
- Combined directory structure
- Unified hooks + Hybrid Python+LLM integration
- Split registry adapted for KB domains (articles, references, media)
- Progressive depth (L0-L3) with auto-promotion
- Skills as subdirectories (40K+ word packages)
- Tiered templates (full/small/stub)
- KB-specific commands (/extract, /link, /export)
- 4-week implementation roadmap

**Status**: 📋 Design complete, ready for implementation

---

### [saga-evolution-comparison.md](saga-evolution-comparison.md)
**Primary source** - Infrastructure patterns from full-stack TypeScript project

**Contents**:
- 10 infrastructure improvements
- Unified post-write hook (50-70% faster)
- Split registry/concepts architecture
- Project-specific pattern files
- Migration path and timeline

**Status**: ✅ Applies to BOTH code and KB templates

---

### [REVIEW-apollo-applicability.md](REVIEW-apollo-applicability.md)
**Critical review** of Apollo patterns for code projects

**Conclusion**: Apollo is a content generation project. Only security patterns apply to code projects.

**Applicable to code projects**:
- Domain-specific WebFetch permissions
- Granular Skill permissions

**Applicable to KB template** (see knowledgebase-template-design.md):
- Hybrid Python+LLM, tiered templates, card-based output, 40K-word skill packages

---

### [apollo-evolution-comparison-ARCHIVED.md](apollo-evolution-comparison-ARCHIVED.md)
**Archived** - Content generation patterns

Kept for reference. Content has been incorporated into knowledgebase-template-design.md.

---

### [recommended-improvements.md](recommended-improvements.md)
**Actionable implementation guide** for code projects, prioritized by ROI

---

## Quick Summary

### Two Template Approach

| Template | Primary Use | Source Patterns |
|----------|-------------|-----------------|
| `claude-project-template` | Software development | Saga-New + Apollo security |
| `claude-knowledgebase-template` | Content/knowledge bases | Saga-New + Apollo content |

---

### Top 7 Improvements for Code Projects (by ROI)

**From Saga-New**:
1. **Unified post-write hook** - 50-70% faster, 2hr effort ⚡ PRIORITY
2. **Session rotation limit** - Prevent bloat, 15min effort
3. **SETTINGS-SCHEMA.md** - Better docs, 1hr effort
4. **Split progress tracking** - Better organization, 1hr effort
5. **Project-specific patterns** - Capture learnings, ongoing

**From Apollo (Security Only)**:
6. **Domain-specific WebFetch** - Whitelist trusted domains, 30min effort
7. **Granular Skill permissions** - Pre-approve only needed skills, 15min effort

---

### KB Template Key Additions (beyond code template)

**From Apollo (Knowledge Management Excellence)**:
1. **Project Bible** - Living document synthesizing all project knowledge
2. **Thread tracking** - Goals/tasks with types, priorities, staleness alerts
3. **Lead tracking** - Early indicators, risks, opportunities (foreshadowing)
4. **Stakeholder management** - Contact profiles with relationship mapping
5. **Session processing** - Systematic workflow for incorporating new information
6. **Visibility controls** - Internal vs public content separation
7. **Stale alerts** - Auto-flag threads not updated in 5+ sessions
8. **Hybrid Python+LLM** - Deterministic cataloging, semantic synthesis

**From Apollo (Content Patterns)**:
9. **Tiered templates** - full/small/stub output control
10. **Skills as subdirectories** - Large skill packages
11. **KB-specific commands** - /project, /session, /extract, /link, /export, /validate

**Professional Domain Flexibility**:
The template generalizes D&D patterns to ANY professional domain:
- Legal (cases, hearings, parties)
- Research (studies, sessions, subjects)
- Consulting (engagements, meetings, stakeholders)
- Medical (patient cases, appointments, specialists)
- Sales (accounts, demos, decision makers)
- Custom (configurable terminology)

**Combined with Saga-New infrastructure** for performance + scalability.

See [knowledgebase-template-design.md](knowledgebase-template-design.md) for full design.

---

### Implementation Priority (Code Template)

```
Week 1: Quick Wins
├─ Day 1-2: Unified hook
├─ Day 3: SETTINGS-SCHEMA + Security permissions
└─ Day 4-5: Progress split

Ongoing: Pattern files (as needed)

When Scaling:
├─ Registry split (>500 files)
└─ Concepts split (>40 concepts)
```

### Implementation Priority (KB Template)

```
Week 1: Infrastructure Foundation (from Saga-New)
├─ Unified hooks, state_utils.py
├─ Split registry structure
└─ SETTINGS-SCHEMA.md

Week 2: Project Management Core (from Apollo) ⭐ KEY
├─ Project Bible template (bible.md)
├─ Thread tracking (threads.md)
├─ Lead/foreshadowing tracking (leads.md)
├─ Stakeholder management (stakeholders.md)
└─ /project new command with domain templates

Week 3: Session Processing (from Apollo) ⭐ KEY
├─ Session processing workflow (hybrid Python+LLM)
├─ /session process command
├─ Summary/recap generation
└─ Stale thread detection (5+ sessions)

Week 4: Knowledge Organization
├─ Progressive depth schema
├─ Concept graph structure
├─ WikiLink processing
└─ Basic commands (initialize, index, deep)

Week 5: Content Patterns (from Apollo)
├─ Tiered templates (full/small/stub)
├─ Skills as subdirectories
├─ /extract command
└─ Visibility controls (Internal/Public)

Week 6: Advanced Features
├─ Concept linking (/link)
├─ Export functionality (/export --client-safe)
├─ Validation (/validate)
└─ Orphan cleanup automation
```

---

## Key Findings

### Performance Optimization
- Consolidated 3 sequential hooks → 1 parallel hook
- ThreadPoolExecutor for concurrent execution
- Silent success, error-only reporting
- **50-70% measured improvement**

### Scalability Patterns
- Split monolithic files by domain
- Registry: domain-specific files
- Concepts: category files
- Smart domain routing logic

### Organization Improvements
- Progress tracking split into 4 specialized files
- Technical debt with priority levels
- Completed tasks historical log
- Architecture notes for decisions

### Developer Experience
- SETTINGS-SCHEMA.md comprehensive reference
- Troubleshooting common hook issues
- Project-specific pattern documentation
- Hooks archive for rollback safety

### Security (from Apollo)
- Domain-specific WebFetch permissions
- Granular Skill permissions
- Explicit security posture

---

## Files to Copy from Saga-New

Ready to copy (minimal adaptation needed):
- `.claude/hooks/unified-post-write.py` ✅
- `.claude/SETTINGS-SCHEMA.md` ✅
- Progress templates (technical_debt.md, completed_tasks.md) ✅

Need customization (domain-specific):
- Registry domain files (adjust path mappings)
- Concepts category files (adjust categories)
- Pattern files (project-specific)

---

## Decision Framework

**Should I use unified hook?**
- Yes: Always (50-70% faster)

**Should I split registry?**
- Yes: >500 files indexed OR file >50KB
- No: <500 files AND file <50KB

**Should I split concepts?**
- Yes: >40 concepts OR file >40KB
- No: <40 concepts AND file <40KB

**Should I create pattern file?**
- Yes: 3+ examples of same pattern OR complex domain
- No: Generic patterns sufficient

**Should I split progress?**
- Yes: Active development with technical debt tracking
- No: Simple maintenance mode

**Should I use domain-specific WebFetch?**
- Yes: Security concerns OR production environments
- No: Trusted development environment only

---

## Metrics to Track

| Metric | Baseline | Target | Measurement |
|--------|----------|--------|-------------|
| Hook execution | ~200ms | <100ms | Time to table update |
| Registry file size | Unbounded | <50KB per file | File size |
| Concepts file size | Unbounded | <40KB per file | File size |
| Active context | Growing | <5000 lines | Line count |

---

## Questions?

1. **Where do I start?**
   → Read [recommended-improvements.md](recommended-improvements.md)

2. **What's the biggest win?**
   → Unified post-write hook (50-70% faster)

3. **What's the safest change?**
   → SETTINGS-SCHEMA.md (documentation only)

4. **What if something breaks?**
   → Rollback plan in recommended-improvements.md

5. **When should I split files?**
   → See decision framework above

6. **What about Apollo patterns?**
   → Most don't apply to code projects. See [REVIEW-apollo-applicability.md](REVIEW-apollo-applicability.md)

---

## Related Documentation

- `.claude/CLAUDE.md` - Project instructions
- `.claude/memory/_index.md` - Knowledge base navigation
- `.claude/memory/patterns/development.md` - Development patterns
- `.claude/hooks/state_utils.py` - Shared hook utilities

---

## Update History

| Date | Change | Reason |
|------|--------|--------|
| 2026-01-23 | Archived Apollo patterns | Not applicable to code projects |
| 2026-01-23 | Added apollo analysis | Content generation patterns (archived) |
| 2026-01-23 | Initial analysis | Saga-new project evolution review |
