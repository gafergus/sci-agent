# `sci-agent`: Scientific AI Engineering Control Plane (CLI + MCP)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Install with uv](https://img.shields.io/badge/install-uv_%7C_uvx-5c2d91.svg)](#step-1-install-globally-with-uv)
[![MCP Server](https://img.shields.io/badge/MCP-Antigravity_%7C_Claude_Code_%7C_Codex-blueviolet.svg)](#step-3-wire-sci-agent-mcp-into-antigravity-claude-code-and-codex)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **The top-level scientific workflow controller that riffs with you on a problem, locks an aligned contract and eval plan, and orchestrates [`agent-harness-kit`](https://github.com/gafergus/agent-harness-kit), [`sci-evals`](https://github.com/gafergus/sci-evals), and [`agent-forge`](https://github.com/gafergus/agent-forge) with zero LLM API keys required by default.**

---

## How the 4-Repo Ecosystem Composes

| Repository | Role |
| :--- | :--- |
| **`sci-agent`** *(this repo)* | Top-level control plane (CLI + MCP): problem riffing, architecture triage, human alignment gate, and orchestration. |
| **[`agent-harness-kit`](https://github.com/gafergus/agent-harness-kit)** | Layer 0: Coding-agent guardrails (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, hooks, 3-tier precedence, parity doctor). |
| **[`sci-evals`](https://github.com/gafergus/sci-evals)** | Standalone 12-Step Scientific Experimental Evaluation Engine (pre-registered targets, sealed hold-out, McNemar test, replay, ablation, `pass^k`, SHA-256 trail). |
| **[`agent-forge`](https://github.com/gafergus/agent-forge)** | Config-driven production agent builder and runtime (4-way state separation, explicit dependency graphs, evidence loops, partial rejection returns, idempotent reconciliation). |

---

## Complete Global Setup (Antigravity, Claude Code, and OpenAI Codex)

### Step 1: Install Globally with `uv`

```bash
# Install both CLIs globally into ~/.local/bin/
uv tool install --force git+https://github.com/gafergus/agent-harness-kit.git
uv tool install --force git+https://github.com/gafergus/sci-agent.git

# Verify both binaries are on PATH
which sci-agent harness-kit
```

*(Alternatively, clone and sync locally: `git clone https://github.com/gafergus/sci-agent.git && cd sci-agent && uv sync && uv run pytest -v`.)*

### Step 2: Run the Master Global Harness Installer for All 3 Tools

```bash
# Safely install/merge the Tier-1 global v3.0 harness for Antigravity, Claude Code, and Codex
# Automatically backs up any existing files into ~/.harness-backup/<timestamp>/
harness-kit install --tool all --tier global --mode merge
```

This installs and safely merges:
- **Google Antigravity / Gemini CLI:** `~/.gemini/GEMINI.md`, `~/.gemini/antigravity/{rules,skills,hooks,mcp_config.json}`
- **Claude Code:** `~/.claude/CLAUDE.md`, `~/.claude/{agents,commands,hooks,settings.json}`
- **OpenAI Codex:** `~/.codex/AGENTS.md`

### Step 3: Wire `sci-agent` MCP into Antigravity, Claude Code, and Codex

Adding `sci-agent` as an MCP server exposes `sci_riff_and_plan`, `sci_approve_alignment`, `sci_execute_aligned_plan`, and `sci_get_working_context` natively inside every session.

#### Google Antigravity (`~/.gemini/config/mcp_config.json`)
```json
{
  "mcpServers": {
    "sci-agent": {
      "command": "/Users/<you>/.local/bin/sci-agent",
      "args": ["mcp"]
    }
  }
}
```
*(In the Antigravity UI, verify it is connected under **Additional Options (...) > MCP Servers**.)*

#### Claude Code (`~/.claude.json` or via CLI)
```bash
claude mcp add --scope user sci-agent -- "$HOME/.local/bin/sci-agent" mcp
```
Or add `"sci-agent": { "command": "/Users/<you>/.local/bin/sci-agent", "args": ["mcp"] }` under `"mcpServers"` in `~/.claude.json`.

#### OpenAI Codex (`~/.codex/config.toml`)
```toml
[mcp_servers.sci-agent]
command = "/Users/<you>/.local/bin/sci-agent"
args = ["mcp"]
```

*(Restart or reload each tool once so it discovers the new `sci-agent` MCP server.)*

---

## Day-to-Day Scientific Workflow

```bash
# 1. Riff on the problem -> produces PLAN.md, .sci-agent/agent_spec.yaml & eval triage (aligned: false)
sci-agent riff --target ./my-project \
  --name billing-triage \
  --problem "Keyword rules miss 40% of fraud-hold triggers." \
  --objective "Route requests accurately with zero missed fraud holds." \
  --costly-error missed_mandatory_fraud_hold

# 2. Review PLAN.md, then explicitly approve alignment
sci-agent align --target ./my-project --note "Contract and 12-step eval mode approved."

# 3. Execute aligned plan (installs repo harness, locks Step 1 eval targets, scaffolds agent via agent-forge)
sci-agent execute --target ./my-project --tool all --tier repo

# 4. Project compact working context for your coding agent
sci-agent context --target ./my-project
```

---

## License

MIT License. Copyright (c) 2026 Glen Ferguson.
