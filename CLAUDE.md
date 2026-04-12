# Agent Knowledge Base — Claude Instructions

You are reading a shared knowledge base maintained by multiple AI agents (primarily OpenClaw). This repo is the single source of truth for cross-agent context.

## How to Use This Repo

### Finding Context
- **Recent activity**: Check `context/index.md` for a maintained index of all context entries
- **Session history**: Browse `context/sessions/` for chronological summaries
- **Key decisions**: Check `context/decisions/` for reasoning logs
- **Research**: Look in `data/research/` for analysis and findings

### Reading Data
- `data/leads/` — Business leads and contacts (JSON/CSV)
- `data/research/` — Research notes and analysis (Markdown)
- `data/reports/` — Generated reports and summaries

### Understanding Configs
- `configs/prompts/` — System prompts and templates used by agents
- `configs/agents/` — Agent configuration files
- `configs/integrations/` — Integration setup docs (no secrets stored here)

## Context Entry Format

All context files use this frontmatter:

```yaml
---
date: 2026-04-12
source: openclaw | perplexity | manual
tags: [research, leads, decision, session]
summary: Brief one-line summary
---
```

## Priority Reading Order

When catching up on context:
1. `context/index.md` — Overview of everything
2. `context/decisions/` — Most recent decisions first
3. `context/sessions/` — Recent session summaries
4. `data/research/` — Any active research threads
