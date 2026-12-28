# `sci-agent` — Scientific AI Engineering Control Plane (CLI + MCP)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Install with uv](https://img.shields.io/badge/install-uv_%7C_uvx-5c2d91.svg)](#install-with-uv)
[![MCP Server](https://img.shields.io/badge/MCP-Antigravity_%7C_Claude_Code_%7C_Codex-blueviolet.svg)](#mcp-server-for-coding-agents)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **The top-level scientific workflow controller that riffs with you on a problem, locks an aligned contract and eval plan, and then orchestrates [`agent-harness-kit`](https://github.com/gafergus/agent-harness-kit), [`sci-evals`](https://github.com/gafergus/sci-evals), and [`agent-forge`](https://github.com/gafergus/agent-forge) with zero LLM API keys required by default.**

---

## How the 4-Repo Ecosystem Composes

| Repository | Role |
| :--- | :--- |
| **`sci-agent`** *(this repo)* | Top-level control plane (CLI + MCP): problem riffing, architecture triage, human alignment gate, and orchestration. |
| **[`agent-harness-kit`](https://github.com/gafergus/agent-harness-kit)** | Layer 0: Coding-agent guardrails (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, hooks, 3-tier precedence, parity doctor). |
| **[`sci-evals`](https://github.com/gafergus/sci-evals)** | Standalone 12-Step Scientific Experimental Evaluation Engine (pre-registered targets, sealed hold-out, McNemar test, replay, ablation, `pass^k`, SHA-256 trail). |
| **[`agent-forge`](https://github.com/gafergus/agent-forge)** | Config-driven production agent builder & runtime (4-way state separation, explicit dependency graphs, evidence loops, partial rejection returns, idempotent reconciliation). |

---

## Install with `uv`

```bash
# Option A: Clone and sync locally (pulls all 3 sibling packages via uv.lock)
git clone https://github.com/gafergus/sci-agent.git
cd sci-agent
uv sync
uv run pytest -v
uv run python examples/explanatory_demo.py

# Option B: Install globally as a CLI + MCP tool
uv tool install git+https://github.com/gafergus/sci-agent.git
```

---

## Quickstart Workflow

```bash
# 1. Riff on the problem -> produces PLAN.md, .sci-agent/agent_spec.yaml & eval triage (aligned: false)
sci-agent riff --target ./my-project \
  --name billing-triage \
  --problem "Keyword rules miss 40% of fraud-hold triggers." \
  --objective "Route requests accurately with zero missed fraud holds." \
  --costly-error missed_mandatory_fraud_hold

# 2. Review PLAN.md, then explicitly approve alignment
sci-agent align --target ./my-project --note "Contract and 12-step eval mode approved."

# 3. Execute aligned plan (installs harness, locks Step 1 eval targets, scaffolds agent via agent-forge)
sci-agent execute --target ./my-project --tool all --tier repo

# 4. Project compact working context for your coding agent
sci-agent context --target ./my-project
```

---

## MCP Server for Coding Agents

Wire `sci-agent mcp` into Antigravity (`mcp_config.json`), Claude Code, or Codex:

```json
{
  "mcpServers": {
    "sci-agent": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/gafergus/sci-agent.git", "sci-agent", "mcp"]
    }
  }
}
```

---

## License

MIT License. Copyright (c) 2026 Glen Ferguson.
