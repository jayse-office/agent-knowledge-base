#!/usr/bin/env python3
"""
update_context.py — Helper script for OpenClaw to push context updates to the knowledge base.

Usage:
    python update_context.py --type session --title "Research on API providers" --content "Found that..."
    python update_context.py --type decision --title "Chose Groq for inference" --content "Reasoning: ..."
    python update_context.py --type research --title "Market analysis Q2" --content "Key findings..."
    python update_context.py --type lead --title "Acme Corp" --content '{"name": "Acme", "contact": "..."}'

Environment:
    GITHUB_TOKEN — GitHub personal access token with repo scope
    REPO — Repository (default: jayse-office/agent-knowledge-base)
"""

import os
import sys
import json
import base64
import argparse
import re
from datetime import datetime
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

REPO = os.environ.get("REPO", "jayse-office/agent-knowledge-base")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API_BASE = f"https://api.github.com/repos/{REPO}/contents"

TYPE_PATHS = {
    "session": "context/sessions",
    "decision": "context/decisions",
    "research": "data/research",
    "report": "data/reports",
    "lead": "data/leads",
    "prompt": "configs/prompts",
    "agent": "configs/agents",
}


def slugify(text: str) -> str:
    """Lowercase, keep only a-z and 0-9, join with hyphens (safe for paths and URLs)."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50].rstrip("-")
    return slug or "entry"


def build_frontmatter(title: str, entry_type: str, tags: list[str] | None = None) -> str:
    tags = tags or [entry_type]
    return f"""---
date: {datetime.now().strftime("%Y-%m-%d")}
source: openclaw
tags: {json.dumps(tags)}
summary: {title}
---
"""


def push_file(path: str, content: str, message: str) -> dict:
    """Create or update a file in the repo via GitHub API."""
    url = f"{API_BASE}/{quote(path, safe='/')}"
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github.v3+json",
        "Content-Type": "application/json",
    }

    # Check if file exists (to get SHA for updates)
    sha = None
    try:
        req = Request(url, headers=headers)
        resp = urlopen(req)
        existing = json.loads(resp.read())
        sha = existing.get("sha")
    except HTTPError as e:
        if e.code != 404:
            raise

    payload = {
        "message": message,
        "content": base64.b64encode(content.encode()).decode(),
    }
    if sha:
        payload["sha"] = sha

    req = Request(url, data=json.dumps(payload).encode(), headers=headers, method="PUT")
    resp = urlopen(req)
    return json.loads(resp.read())


def main():
    parser = argparse.ArgumentParser(description="Push context updates to the knowledge base")
    parser.add_argument("--type", required=True, choices=TYPE_PATHS.keys(), help="Type of entry")
    parser.add_argument("--title", required=True, help="Title/summary of the entry")
    parser.add_argument("--content", required=True, help="Content body (markdown or JSON)")
    parser.add_argument("--tags", nargs="*", help="Optional tags")
    parser.add_argument("--filename", help="Custom filename (auto-generated if omitted)")
    args = parser.parse_args()

    if not TOKEN:
        print("Error: GITHUB_TOKEN environment variable is required", file=sys.stderr)
        sys.exit(1)

    # Build the file
    date_str = datetime.now().strftime("%Y-%m-%d")
    slug = args.filename or f"{date_str}_{slugify(args.title)}"
    ext = ".json" if args.type == "lead" else ".md"
    path = f"{TYPE_PATHS[args.type]}/{slug}{ext}"

    if ext == ".md":
        body = build_frontmatter(args.title, args.type, args.tags) + "\n" + args.content
    else:
        body = args.content

    commit_msg = f"[{args.type}] {args.title}"
    result = push_file(path, body, commit_msg)
    print(f"✓ Pushed to {path}")
    print(f"  URL: {result['content']['html_url']}")


if __name__ == "__main__":
    main()
