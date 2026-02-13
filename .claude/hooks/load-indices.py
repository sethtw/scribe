#!/usr/bin/env python3
"""SessionStart hook: Load memory indices and provide navigation guidance.

Outputs a system message that includes:
1. Links to key memory indices (_registry.md, _concepts.md, _index.md)
2. Recently analyzed files (L2/L3)
3. Navigation guidance for Claude

This ensures Claude has immediate awareness of available knowledge without
needing to read full files upfront.
"""

import json
import sys
from pathlib import Path


def get_recent_analyses(registry_path: Path, limit: int = 5) -> list[dict]:
    """Extract recently analyzed entries from registry."""
    try:
        content = registry_path.read_text()
        recent = []

        # Parse L2/L3 entries (simplified - looks for registry/ links)
        for line in content.split('\n'):
            if 'registry/' in line and '.md)' in line:
                # Extract link and title
                if '[' in line and ']' in line:
                    start = line.index('[') + 1
                    end = line.index(']', start)
                    title = line[start:end]

                    # Extract path
                    path_start = line.index('(', end) + 1
                    path_end = line.index(')', path_start)
                    path = line[path_start:path_end]

                    recent.append({
                        'title': title,
                        'path': f".claude/memory/{path}"
                    })

                    if len(recent) >= limit:
                        break

        return recent
    except Exception:
        return []


def main():
    """Generate system message with memory navigation guidance."""
    repo_root = Path(__file__).parent.parent.parent
    memory_dir = repo_root / ".claude" / "memory"

    registry_path = memory_dir / "_registry.md"
    concepts_path = memory_dir / "_concepts.md"
    index_path = memory_dir / "_index.md"

    # Get recent analyses
    recent_analyses = get_recent_analyses(registry_path, limit=5)

    # Build system message
    message_lines = [
        "📚 MEMORY SYSTEM AVAILABLE",
        "",
        "Before answering questions about this codebase, consult the memory indices:",
        "",
        "**Core Indices** (read these first for context):",
        f"  • @{index_path.relative_to(repo_root)} - Master navigation hub",
        f"  • @{registry_path.relative_to(repo_root)} - Document registry (L0-L3 analysis)",
        f"  • @{concepts_path.relative_to(repo_root)} - Concept index with cross-references",
        "",
    ]

    if recent_analyses:
        message_lines.append("**Recently Analyzed** (deep dive available):")
        for analysis in recent_analyses:
            message_lines.append(f"  • @{analysis['path']} - {analysis['title']}")
        message_lines.append("")

    message_lines.extend([
        "**When to Use Memory**:",
        "  1. User asks 'how does X work?' → Check _registry.md for analyzed docs",
        "  2. User asks about concepts → Check _concepts.md for definitions",
        "  3. User asks 'where is X?' → Check _index.md for file locations",
        "  4. Before /deep analysis → Check if already analyzed to avoid duplicate work",
        "",
        "**Navigation Pattern**:",
        "  _index.md (find topic) → _registry.md (get link) → registry/*.md (full analysis)",
        "",
        "💡 Use Read tool to load these indices when needed. They contain:",
        "   - Architecture patterns and design decisions",
        "   - Integration points and dependencies",
        "   - Code complexity assessments",
        "   - Cross-references to source files",
    ])

    system_message = "\n".join(message_lines)

    # Output as JSON for Claude
    result = {
        "systemMessage": system_message
    }

    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Fail gracefully - don't block session start
        print(json.dumps({"systemMessage": f"Memory system available at .claude/memory/ (load error: {e})"}), file=sys.stderr)
        sys.exit(0)
