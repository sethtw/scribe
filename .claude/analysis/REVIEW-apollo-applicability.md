# Apollo Patterns: Code Project Applicability Review

> Critical assessment of which Apollo patterns apply to software development projects

**Reviewer**: Opus
**Date**: 2026-01-23

---

## Summary

Apollo is a **text-based knowledge base for D&D campaign management** - fundamentally different from software development. Most patterns identified do NOT apply to code projects.

**Verdict**: Keep 2-3 learnings, archive the rest as "different domain."

---

## Pattern-by-Pattern Assessment

### ❌ NOT Applicable

| Pattern | Domain | Why Not Applicable to Code Projects |
|---------|--------|-------------------------------------|
| **Hybrid Python+LLM** | Content cataloging | Code projects use git, grep, standard dev tools. No need to catalog 1000s of documents. |
| **Tiered templates (full/small/stub)** | Content verbosity | Code generates code, not variable-length prose. Templates produce consistent output. |
| **Card-based output** | D&D content | "Cards" are a D&D concept (encounter cards, NPC cards). Code doesn't use cards. |
| **Templates as subdirectories** | Adventure analysis | Code templates are single files. No need for "encounter_card_full.md" variants. |
| **Skills with 40K+ words docs** | D&D tactical mapper | Code skills (tdd-workflow, security-review) are 200-500 lines, not 40K words. |
| **Template versioning** | Content evolution | Overkill. Code templates change with code, tracked in git. |
| **Command examples directory** | D&D comparisons | Examples like "tiered_comparison.md" show D&D output at different sizes. |
| **Separate settings.json** | StatusLine | Marginal value. Can be in settings.local.json. |

### ✅ Applicable (Universal Security)

| Pattern | Why Applicable | How to Apply |
|---------|---------------|--------------|
| **Domain-specific WebFetch** | Security best practice | Whitelist trusted domains: `WebFetch(domain:docs.example.com)` |
| **Granular Skill permissions** | Security best practice | Only pre-approve needed skills: `Skill(commit)`, `Skill(review)` |

### ⚠️ Conditionally Applicable (Rare Edge Cases)

| Pattern | When It Might Apply | Threshold |
|---------|---------------------|-----------|
| **Skill subdirectory** | If a code skill genuinely needs 3+ files | Very rare - most code skills are single files |

---

## What the Analysis Got Wrong

### 1. Treating Content Patterns as Universal

The README lists "Top 10 Universal Improvements" but #6-9 are content-generation-specific:
- Skills as subdirectories (Apollo's 40K-word D&D mapper)
- Templates as subdirectories (D&D adventure templates)
- Tiered template sizes (prose verbosity control)
- Card-based output (D&D cards)

**Fix**: Remove these from "universal" recommendations.

### 2. Implementation Roadmap Includes Content Generation

```
Week 2: Content Generation (Apollo)
├─ Day 1-2: Tiered templates (if applicable)
└─ Day 3-5: Card-based output (if applicable)
```

**Fix**: Remove Week 2 entirely. This template is for code projects.

### 3. Decision Framework Includes Irrelevant Questions

- "Should I use tiered templates?" - No, you're writing code
- "Should I use card-based output?" - No, you're writing code
- "Should I use hybrid Python+LLM?" - No, use standard dev tools

**Fix**: Remove Apollo-specific decision questions.

### 4. Pattern Synergy Matrix Conflates Domains

| Use Case | Saga-New Patterns | Apollo Patterns |
|----------|-------------------|-----------------|
| **Knowledge Bases** | Split concepts | Hybrid Python+LLM, Card structure |

**Fix**: Remove non-code rows. This template isn't for knowledge bases.

---

## Recommended Changes

### 1. Archive apollo-evolution-comparison.md

Rename to `apollo-evolution-comparison-ARCHIVED.md` with header:

```markdown
> ⚠️ **ARCHIVED**: Apollo patterns are for content generation/knowledge bases,
> not software development. Kept for reference only. See REVIEW-apollo-applicability.md.
```

### 2. Simplify README.md

**Remove**:
- Apollo patterns from "Top 10 Universal"
- "Week 2: Content Generation" from roadmap
- Apollo-specific decision framework questions
- Content generation rows from Pattern Synergy

**Keep**:
- Saga-New patterns (all relevant)
- Security patterns: domain-specific WebFetch, granular Skill permissions

### 3. Update recommended-improvements.md

Remove Apollo-specific action items. Add security patterns only.

---

## What to Actually Take from Apollo

### 1. Security Permissions Pattern

**Add to template**:
```json
{
  "permissions": {
    "allow": [
      "WebFetch(domain:docs.yourproject.com)",
      "WebFetch(domain:api.yourproject.com)",
      "Skill(commit)",
      "Skill(review)",
      "Skill(test-gen)"
    ]
  }
}
```

**Benefit**: Explicit security posture, no accidental fetches to untrusted domains.

### 2. Principle: Organize by Complexity

Apollo's lesson (abstracted): When something grows complex, organize into subdirectories.

**For code projects**:
- Skills: Almost never need subdirectories (200-500 lines typical)
- Templates: Almost never need subdirectories
- Patterns: Maybe, if a pattern file exceeds 1000 lines

**Threshold for code**: Much higher than Apollo (10K+ words vs 500 lines)

### 3. Principle: Use Appropriate Tools

Apollo offloads deterministic work to Python. For code projects:
- Use git, not custom scripts
- Use grep/glob, not custom cataloging
- Use standard dev tools

**Learning**: Don't over-engineer. Standard tools exist for code projects.

---

## Revised Recommendations

### From Saga-New (All Applicable) ✅

1. **Unified post-write hook** - 50-70% faster
2. **Session rotation limit** - Prevent bloat
3. **SETTINGS-SCHEMA.md** - Better documentation
4. **Split progress tracking** - Technical debt, completed tasks
5. **Project-specific patterns** - Capture learnings

### From Apollo (Security Only) ✅

6. **Domain-specific WebFetch** - Whitelist trusted domains
7. **Granular Skill permissions** - Only pre-approve needed skills

### Not Applicable (Archive) ❌

- Hybrid Python+LLM
- Tiered templates
- Card-based output
- Skills as subdirectories (40K words)
- Templates as subdirectories
- Template versioning
- Command examples directory

---

## Action Items

- [ ] Archive apollo-evolution-comparison.md
- [ ] Rewrite README.md for code projects only
- [ ] Update recommended-improvements.md (remove Apollo content patterns)
- [ ] Add security permissions section to saga-evolution-comparison.md
- [ ] Consider adding SETTINGS-SCHEMA section on permission patterns

---

## Conclusion

The Sonnet analysis was thorough but missed the fundamental difference: **Apollo is a content generation project, not a code project**. Most of its patterns solve content problems (verbosity, cataloging, structured output) that don't exist in software development.

**Keep from Apollo**: Security permission patterns
**Archive from Apollo**: Everything else

The saga-new analysis remains fully applicable and should be the primary source of improvements.
