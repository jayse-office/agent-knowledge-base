#!/usr/bin/env python3
"""
sync_index.py — Rebuild context/index.md from all entries in the repo.

Scans context/sessions/, context/decisions/, and data/research/ for markdown
files with YAML frontmatter and rebuilds the index.

Designed to run as a GitHub Action on every push, or manually.
"""

import os
import re
from pathlib import Path
from datetime import datetime

REPO_ROOT = Path(__file__).parent.parent
INDEX_PATH = REPO_ROOT / "context" / "index.md"

SCAN_DIRS = {
    "Sessions": REPO_ROOT / "context" / "sessions",
    "Decisions": REPO_ROOT / "context" / "decisions",
    "Research": REPO_ROOT / "data" / "research",
    "Reports": REPO_ROOT / "data" / "reports",
    "Leads": REPO_ROOT / "data" / "leads",
}

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)


def parse_frontmatter(filepath: Path) -> dict:
    """Extract frontmatter fields from a markdown file."""
    try:
        text = filepath.read_text(encoding="utf-8")
    except Exception:
        return {}

    match = FRONTMATTER_RE.match(text)
    if not match:
        return {"summary": filepath.stem, "date": "unknown"}

    fm = {}
    for line in match.group(1).strip().split("\n"):
        if ":" in line:
            key, val = line.split(":", 1)
            fm[key.strip()] = val.strip()
    return fm


def scan_section(name: str, directory: Path) -> list[str]:
    """Scan a directory and return formatted index lines."""
    if not directory.exists():
        return []

    entries = []
    # Links use repo-root paths with a leading "/" so they resolve on GitHub
    # and still show the full path agents use to open files.
    for f in sorted(directory.rglob("*.md"), reverse=True):
        fm = parse_frontmatter(f)
        date = fm.get("date", "unknown")
        summary = fm.get("summary", f.stem)
        source = fm.get("source", "unknown")
        rel_path = f.relative_to(REPO_ROOT).as_posix()
        entries.append(f"- **[{summary}](/{rel_path})** — {date} (source: {source})")

    # Also pick up structured data files (leads, etc.)
    for ext, label in (("json", "JSON"), ("csv", "CSV")):
        for f in sorted(directory.rglob(f"*.{ext}"), reverse=True):
            rel_path = f.relative_to(REPO_ROOT).as_posix()
            entries.append(f"- **[{f.stem}](/{rel_path})** — {label} data file")

    return entries


def rebuild_index():
    """Rebuild the full index file."""
    lines = [
        "# Context Index\n",
        f"> Auto-rebuilt on {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}",
        "> Updated automatically via GitHub Actions on every push.\n",
    ]

    total = 0
    for section_name, directory in SCAN_DIRS.items():
        entries = scan_section(section_name, directory)
        total += len(entries)
        lines.append(f"## {section_name}\n")
        if entries:
            lines.extend(entries)
        else:
            lines.append("_No entries yet._")
        lines.append("")

    lines.append(f"\n---\n_Total entries: {total}_")

    INDEX_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Index rebuilt with {total} entries → {INDEX_PATH}")


if __name__ == "__main__":
    rebuild_index()
