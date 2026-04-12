---
date: 2026-04-12
source: perplexity
tags: [session, setup]
summary: Initial knowledge base setup
---

# Initial Setup

Created the agent-knowledge-base repository as a shared context store for OpenClaw and Claude Desktop.

## Structure
- `context/` — Agent memory, session logs, decision records
- `data/` — Business data, leads, research, reports
- `configs/` — Prompts, agent configs, integration docs
- `scripts/` — Automation helpers for pushing updates

## Connections
- **OpenClaw** writes via GitHub API (using `scripts/update_context.py` pattern)
- **Claude Desktop** reads via MCP (GitHub MCP server)
- **GitHub Actions** auto-rebuilds `context/index.md` on every push
