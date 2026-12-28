"""End-to-end tests for sci-agent control plane (riff, alignment gate, 3-package orchestration, and MCP server)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sci_agent import approve_alignment, execute_aligned_plan, get_working_context, recommend_architecture, riff_and_create_plan
from sci_agent.mcp_server import handle_rpc


def test_architecture_triage_prevents_online_llm_in_high_throughput() -> None:
    high_vol = recommend_architecture(daily_volume=10_000_000, latency_budget_ms=15, ambiguous_inputs=True, uses_llm=True)
    assert high_vol["pattern"] == "offline_llm_compiled"

    det = recommend_architecture(daily_volume=500, latency_budget_ms=200, ambiguous_inputs=False, uses_llm=False)
    assert det["pattern"] == "deterministic_code"

    ag = recommend_architecture(daily_volume=2000, latency_budget_ms=2500, ambiguous_inputs=True, uses_llm=True)
    assert ag["pattern"] == "bounded_agent_with_safeguards"


def test_full_control_plane_alignment_gate_and_three_repo_orchestration(tmp_path: Path) -> None:
    draft = riff_and_create_plan(
        target_dir=tmp_path,
        name="demo-triage",
        problem="Triage ambiguous client requests safely.",
        objective="Classify requests with zero missed mandatory checks.",
        constraints=["Zero PII in logs"],
        acceptance=["0 missed checks", "Beats baseline (p < 0.05)"],
        costly_error="missed_mandatory_check",
    )
    assert draft["aligned"] is False
    assert draft["eval_mode"] == "experimental_12_step"
    assert (tmp_path / "PLAN.md").is_file()

    # Execution MUST be blocked before human alignment
    with pytest.raises(PermissionError):
        execute_aligned_plan(tmp_path)

    # Human approves alignment -> executes agent-harness-kit + sci-evals + agent-forge
    approve_alignment(tmp_path, note="Aligned and ready.")
    res = execute_aligned_plan(tmp_path, tool="all", tier="repo")
    assert res["status"] == "READY_FOR_ITERATION"
    assert res["harness_doctor_passed"] is True
    assert res["eval_targets_locked"] is True
    assert (tmp_path / "GEMINI.md").is_file()
    assert (tmp_path / "CLAUDE.md").is_file()
    assert (tmp_path / "AGENTS.md").is_file()
    assert (tmp_path / ".sci-evals/targets.json").is_file()
    assert (tmp_path / "CONTRACT.yaml").is_file()
    assert (tmp_path / "WORKFLOW.yaml").is_file()
    assert (tmp_path / "agent_runtime/safeguards.py").is_file()

    ctx = get_working_context(tmp_path)
    assert "Classify requests with zero missed mandatory checks." in ctx
    assert "bounded_agent_with_safeguards" in ctx


def test_mcp_server_jsonrpc_flow(tmp_path: Path) -> None:
    listed = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    tool_names = [t["name"] for t in listed["result"]["tools"]]
    assert "sci_riff_and_plan" in tool_names
    assert "sci_execute_aligned_plan" in tool_names

    r1 = handle_rpc(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "sci_riff_and_plan",
                "arguments": {
                    "target_dir": str(tmp_path),
                    "name": "mcp-demo",
                    "problem": "Route support escalations",
                    "objective": "Never miss fraud hold",
                    "constraints": ["Zero PII"],
                    "acceptance": ["0 missed holds"],
                    "costly_error": "missed_hold",
                },
            },
        }
    )
    assert json.loads(r1["result"]["content"][0]["text"])["aligned"] is False

    handle_rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "sci_approve_alignment", "arguments": {"target_dir": str(tmp_path)}}})
    r3 = handle_rpc({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "sci_execute_aligned_plan", "arguments": {"target_dir": str(tmp_path)}}})
    exec_out = json.loads(r3["result"]["content"][0]["text"])
    assert exec_out["harness_doctor_passed"] is True
    assert exec_out["eval_targets_locked"] is True
