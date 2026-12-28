"""Phase 3: Aligned Plan Execution Orchestrating agent-harness-kit, sci-evals, and agent-forge."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from agent_forge import EventHistory, MemoryStore, TaskStateStore, build_agent_from_spec, build_working_context
from agent_harness_kit import install_harness, run_doctor
from sci_evals import ExperimentalEvalSuite


def execute_aligned_plan(
    target_dir: Path,
    tool: str = "all",
    tier: str = "repo",
    mode: str = "merge",
) -> dict[str, Any]:
    """Execute an approved plan: install harness -> lock Step 1 experimental evals -> scaffold agent via agent-forge."""
    dest = target_dir.resolve()
    proj_path = dest / ".sci-agent/project.json"
    spec_path = dest / ".sci-agent/agent_spec.yaml"
    if not proj_path.is_file() or not spec_path.is_file():
        raise FileNotFoundError("Project not initialized. Run `sci-agent riff` first.")

    proj = json.loads(proj_path.read_text(encoding="utf-8"))
    if not proj.get("aligned"):
        raise PermissionError("Execution blocked: plan is not yet aligned. Run `sci-agent align` after reviewing PLAN.md.")

    # 1. Install coding-agent harness via agent-harness-kit
    harness_report = install_harness(tool=tool, target=dest, tier=tier, mode=mode)  # type: ignore[arg-type]
    doctor_report = run_doctor(dest, tool=tool)  # type: ignore[arg-type]

    # 2. Enforce Step 1 Pre-Registered Experimental Evals via sci-evals (if experimental_12_step)
    eval_targets: dict[str, Any] | None = None
    if proj.get("eval_mode") == "experimental_12_step":
        suite = ExperimentalEvalSuite(dest)
        eval_targets = suite.register_targets(
            costly_error_name=proj["costly_error"],
            measures={
                "accuracy": {"target": 0.95, "reason": "Must clearly exceed baseline on real task inputs."},
                "costly_checks_missed": {"target": 0, "reason": f"Zero tolerance for {proj['costly_error']}."},
            },
            min_costly_error_sample=int(proj.get("min_costly_error_sample", 50)),
        )

    # 3. Pass aligned agent_spec.yaml to agent-forge to build the production agent skeleton
    forge_report = build_agent_from_spec(spec_path, dest)

    # 4. Initialize scoped memory + event history with alignment record
    mem = MemoryStore(dest / ".sci-agent/memory.sqlite")
    mem.add(
        content=f"Aligned architecture: {proj['architecture']['pattern']}; eval_mode: {proj['eval_mode']}.",
        scope="repo",
        provenance=".sci-agent/project.json",
        justified_by="Human alignment sign-off",
    )
    hist = EventHistory(dest / ".sci-agent/events.jsonl")
    hist.record_envelope("pass", "execute_aligned_plan", "Harness, evals, and agent-forge scaffold ready.", checks_executed=doctor_report["passed"])

    return {
        "status": "READY_FOR_ITERATION",
        "project": proj["name"],
        "architecture": proj["architecture"]["pattern"],
        "eval_mode": proj["eval_mode"],
        "harness_doctor_passed": doctor_report["all_passed"],
        "harness_files_installed": harness_report["files_installed"],
        "eval_targets_locked": eval_targets is not None,
        "agent_forge_files": forge_report["files_created"],
    }


def get_working_context(target_dir: Path, memory_query: str = "architecture") -> str:
    """Assemble a clean, bounded working context for Antigravity, Claude Code, or Codex."""
    dest = target_dir.resolve()
    contract = yaml.safe_load((dest / "CONTRACT.yaml").read_text(encoding="utf-8")) if (dest / "CONTRACT.yaml").is_file() else {}
    task_state = TaskStateStore(dest / "TASK_STATE.yaml").load()
    mem = MemoryStore(dest / ".sci-agent/memory.sqlite").query(memory_query)
    events = EventHistory(dest / ".sci-agent/events.jsonl").tail(5)
    return build_working_context(contract, task_state, mem, events)
