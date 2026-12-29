"""Stdio JSON-RPC 2.0 MCP Server exposing sci-agent to Antigravity, Claude Code, and Codex."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from sci_agent.orchestrator import execute_aligned_plan, get_working_context
from sci_agent.planner import approve_alignment, riff_and_create_plan

TOOLS = [
    {
        "name": "sci_riff_and_plan",
        "description": "Riff on a business/science problem, triage architecture & eval rigor, and draft CONTRACT + PLAN awaiting human alignment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_dir": {"type": "string"},
                "name": {"type": "string"},
                "problem": {"type": "string"},
                "objective": {"type": "string"},
                "constraints": {"type": "array", "items": {"type": "string"}},
                "acceptance": {"type": "array", "items": {"type": "string"}},
                "costly_error": {"type": "string"},
                "daily_volume": {"type": "integer", "default": 1000},
                "latency_budget_ms": {"type": "integer", "default": 2000},
            },
            "required": ["target_dir", "name", "problem", "objective", "constraints", "acceptance", "costly_error"],
        },
    },
    {
        "name": "sci_approve_alignment",
        "description": "Record explicit human alignment sign-off to unlock plan execution.",
        "inputSchema": {
            "type": "object",
            "properties": {"target_dir": {"type": "string"}, "note": {"type": "string"}},
            "required": ["target_dir"],
        },
    },
    {
        "name": "sci_execute_aligned_plan",
        "description": "Run agent-harness-kit, sci-evals Step 1 target lock, and agent-forge build for an aligned project.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_dir": {"type": "string"},
                "tool": {"type": "string", "default": "all"},
                "tier": {"type": "string", "default": "repo"},
            },
            "required": ["target_dir"],
        },
    },
    {
        "name": "sci_get_working_context",
        "description": "Return a compact, token-budgeted working context (Contract + TaskState + non-expired Memory + recent Event Envelopes).",
        "inputSchema": {
            "type": "object",
            "properties": {"target_dir": {"type": "string"}, "memory_query": {"type": "string", "default": "architecture"}},
            "required": ["target_dir"],
        },
    },
]


def handle_rpc(req: dict[str, Any]) -> dict[str, Any]:
    rid = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "sci-agent", "version": "0.1.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "sci_riff_and_plan":
                out = riff_and_create_plan(
                    target_dir=Path(args["target_dir"]),
                    name=args["name"],
                    problem=args["problem"],
                    objective=args["objective"],
                    constraints=args["constraints"],
                    acceptance=args["acceptance"],
                    costly_error=args["costly_error"],
                    daily_volume=int(args.get("daily_volume", 1000)),
                    latency_budget_ms=int(args.get("latency_budget_ms", 2000)),
                )
            elif name == "sci_approve_alignment":
                out = approve_alignment(Path(args["target_dir"]), note=args.get("note", "Approved via MCP"))
            elif name == "sci_execute_aligned_plan":
                out = execute_aligned_plan(
                    Path(args["target_dir"]),
                    tool=args.get("tool", "all"),
                    tier=args.get("tier", "repo"),
                )
            elif name == "sci_get_working_context":
                out = {"context": get_working_context(Path(args["target_dir"]), memory_query=args.get("memory_query", "architecture"))}
            else:
                return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]},
            }
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32000, "message": str(exc)}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unsupported method: {method}"}}


def serve_stdio() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        # JSON-RPC 2.0 notifications (e.g. notifications/initialized) have no id and must not receive a response
        if "id" not in req:
            continue
        resp = handle_rpc(req)
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
