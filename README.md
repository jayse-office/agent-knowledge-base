# Agent Knowledge Base

A shared, structured knowledge base designed for **OpenClaw** to write to and **Claude Desktop** (or any Claude AI) to read from — keeping all your AI agents context-current.

## Structure

```
├── context/              # Agent memory, conversation summaries, session notes
│   ├── sessions/         # Timestamped conversation/task summaries
│   ├── decisions/        # Key decisions and reasoning logs
│   └── index.md          # Auto-maintained index of all context entries
│
├── data/                 # Business data, leads, workflow outputs
│   ├── leads/            # CRM-style lead/contact data
│   ├── research/         # Research findings and analysis
│   └── reports/          # Generated reports and summaries
│
├── configs/              # Agent configurations, prompts, integration files
│   ├── prompts/          # System prompts and prompt templates
│   ├── agents/           # Agent configuration files
│   └── integrations/     # API keys config (use env vars, not plaintext)
│
├── scripts/              # Automation scripts
│   ├── update_context.py # Script for OpenClaw to push updates
│   └── sync_index.py     # Auto-rebuild the context index
│
├── .github/
│   └── workflows/
│       └── index-update.yml  # GitHub Action: auto-rebuild index on push
│
└── CLAUDE.md             # Instructions Claude Desktop reads automatically
```

## How It Works

### OpenClaw → GitHub (Write)
OpenClaw pushes updates via the GitHub API or git commands:
- Session summaries go to `context/sessions/`
- Research and data go to `data/`
- Config changes go to `configs/`

Use `scripts/update_context.py` as a reference for the API format.

### Claude Desktop → GitHub (Read)
Claude Desktop connects via **MCP (Model Context Protocol)** using the official GitHub MCP server. This gives Claude real-time access to read any file in this repo.

## Quick Start

### 1. OpenClaw Setup
Point your OpenClaw agent to this repo. It can use the GitHub API to create/update files:

```
PUT /repos/jayse-office/agent-knowledge-base/contents/{path}
```

Or use the helper script pattern in `scripts/update_context.py`.

### 2. Claude Desktop Setup
Add the GitHub MCP server to your Claude Desktop config. See `CLAUDE.md` for the full instructions Claude will read automatically.

## Conventions

- **Filenames**: Use `YYYY-MM-DD_topic-slug.md` format for dated entries
- **Context entries**: Always include a YAML frontmatter block with `date`, `source`, `tags`
- **Data files**: Use JSON or CSV for structured data, Markdown for notes
- **Never commit secrets**: Use environment variables for API keys
