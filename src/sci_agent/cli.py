"""CLI Entrypoint for `sci-agent` (riff, align, execute, context, mcp)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from sci_agent.mcp_server import serve_stdio
from sci_agent.orchestrator import execute_aligned_plan, get_working_context
from sci_agent.planner import approve_alignment, riff_and_create_plan


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="sci-agent",
        description="Scientific AI Engineering Control Plane: riff -> align -> execute (harness + sci-evals + agent-forge).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_riff = sub.add_parser("riff", help="Frame a problem, triage architecture & eval rigor, and draft PLAN.md.")
    p_riff.add_argument("--target", type=Path, default=Path("."))
    p_riff.add_argument("--name", required=True)
    p_riff.add_argument("--problem", required=True)
    p_riff.add_argument("--objective", required=True)
    p_riff.add_argument("--costly-error", required=True)
    p_riff.add_argument("--constraint", action="append", default=["Preserve existing APIs", "Zero PII in logs"])
    p_riff.add_argument("--acceptance", action="append", default=["Beat baseline (p < 0.05)", "0 missed costly checks"])
    p_riff.add_argument("--daily-volume", type=int, default=1000)
    p_riff.add_argument("--latency-ms", type=int, default=2000)

    p_align = sub.add_parser("align", help="Record explicit human alignment sign-off to unlock execution.")
    p_align.add_argument("--target", type=Path, default=Path("."))
    p_align.add_argument("--note", default="Approved plan, contract, and eval targets.")

    p_exec = sub.add_parser("execute", help="Execute an aligned plan (agent-harness-kit + sci-evals + agent-forge).")
    p_exec.add_argument("--target", type=Path, default=Path("."))
    p_exec.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")
    p_exec.add_argument("--tier", choices=["repo", "layered"], default="repo")

    p_ctx = sub.add_parser("context", help="Print compact bounded working context for coding agents.")
    p_ctx.add_argument("--target", type=Path, default=Path("."))
    p_ctx.add_argument("--query", default="architecture")

    sub.add_parser("mcp", help="Run the stdio JSON-RPC 2.0 MCP server for Antigravity, Claude Code, and Codex.")

    args = parser.parse_args()
    if args.cmd == "riff":
        res = riff_and_create_plan(
            target_dir=args.target,
            name=args.name,
            problem=args.problem,
            objective=args.objective,
            constraints=args.constraint,
            acceptance=args.acceptance,
            costly_error=args.costly_error,
            daily_volume=args.daily_volume,
            latency_budget_ms=args.latency_ms,
        )
        print(json.dumps(res, indent=2))
    elif args.cmd == "align":
        print(json.dumps(approve_alignment(args.target, note=args.note), indent=2))
    elif args.cmd == "execute":
        print(json.dumps(execute_aligned_plan(args.target, tool=args.tool, tier=args.tier), indent=2))
    elif args.cmd == "context":
        print(get_working_context(args.target, memory_query=args.query))
    elif args.cmd == "mcp":
        serve_stdio()


if __name__ == "__main__":
    main()
