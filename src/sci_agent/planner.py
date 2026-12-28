"""Phase 1 & 2: Problem Riffing, Architecture Triage, Contract Drafting, and Explicit Human Alignment Gate."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any

import yaml

from sci_evals import triage_eval_mode


def recommend_architecture(daily_volume: int, latency_budget_ms: int, ambiguous_inputs: bool, uses_llm: bool) -> dict[str, str]:
    """Decide whether a problem belongs in deterministic code, offline-compiled rules, or a bounded online agent."""
    if not uses_llm and not ambiguous_inputs:
        return {
            "pattern": "deterministic_code",
            "rationale": "Unambiguous inputs with no LLM requirement; pure typed code is faster, cheaper, and 100% deterministic.",
        }
    if daily_volume >= 1_000_000 or latency_budget_ms <= 50:
        return {
            "pattern": "offline_llm_compiled",
            "rationale": (
                f"High throughput ({daily_volume:,}/day) or tight latency ({latency_budget_ms} ms) forbids online LLM calls "
                "on the hot path. Use LLMs offline to compile rules/configs and run zero-LLM production code."
            ),
        }
    return {
        "pattern": "bounded_agent_with_safeguards",
        "rationale": "Ambiguous inputs at manageable throughput justify a bounded agent wrapped in deterministic safeguards and 12-step evals.",
    }


def riff_and_create_plan(
    target_dir: Path,
    name: str,
    problem: str,
    objective: str,
    constraints: list[str],
    acceptance: list[str],
    costly_error: str,
    daily_volume: int = 1000,
    latency_budget_ms: int = 2000,
    ambiguous_inputs: bool = True,
    uses_llm: bool = True,
    min_costly_error_sample: int = 50,
    costly_error_keywords: list[str] | None = None,
    working_hypotheses: list[str] | None = None,
) -> dict[str, Any]:
    """Riff on a problem, triage architecture & eval rigor, and write draft artifacts awaiting human alignment."""
    dest = target_dir.resolve()
    sci_dir = dest / ".sci-agent"
    sci_dir.mkdir(parents=True, exist_ok=True)

    arch = recommend_architecture(daily_volume, latency_budget_ms, ambiguous_inputs, uses_llm)
    eval_triage = triage_eval_mode(
        uses_llm_or_stochastic_model=uses_llm,
        has_costly_error=bool(costly_error),
        open_ended_or_ambiguous_inputs=ambiguous_inputs,
        multi_step_tool_use=(arch["pattern"] == "bounded_agent_with_safeguards"),
    )

    project_state = {
        "name": name,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "aligned": False,
        "alignment_note": "",
        "problem": problem,
        "architecture": arch,
        "eval_mode": eval_triage.eval_mode,
        "eval_triage": eval_triage.to_dict(),
        "costly_error": costly_error,
        "min_costly_error_sample": min_costly_error_sample,
        "open_questions_for_user": [
            f"Confirm architecture pattern '{arch['pattern']}': {arch['rationale']}",
            f"Confirm eval mode '{eval_triage.eval_mode}' and costly error '{costly_error}' (min sample {min_costly_error_sample}).",
            "Review constraints and acceptance criteria in .sci-agent/agent_spec.yaml before running `sci-agent align`.",
        ],
    }

    agent_spec = {
        "name": name,
        "objective": objective,
        "constraints": constraints,
        "acceptance": acceptance,
        "working_hypotheses": working_hypotheses or [f"Hypothesis 1: {arch['pattern']} with deterministic add-back satisfies acceptance."],
        "costly_error_keywords": costly_error_keywords or ["wire transfer", "bank routing", "override policy"],
    }

    (sci_dir / "project.json").write_text(json.dumps(project_state, indent=2) + "\n", encoding="utf-8")
    (sci_dir / "agent_spec.yaml").write_text(yaml.safe_dump(agent_spec, sort_keys=False), encoding="utf-8")

    plan_md = (
        f"# Execution Plan: {name}\n\n"
        f"> **Status:** AWAITING HUMAN ALIGNMENT (`aligned: false`)\n\n"
        f"## 1. Problem & Objective\n- **Problem:** {problem}\n- **Objective:** {objective}\n\n"
        f"## 2. Architecture & Eval Triage\n"
        f"- **Pattern:** `{arch['pattern']}` ({arch['rationale']})\n"
        f"- **Eval Mode:** `{eval_triage.eval_mode}`\n"
        f"- **Costly Error:** `{costly_error}` (min sample: `{min_costly_error_sample}`)\n\n"
        f"## 3. Immutable Constraints\n" + "\n".join(f"- {c}" for c in constraints) + "\n\n"
        f"## 4. Acceptance Criteria\n" + "\n".join(f"- {a}" for a in acceptance) + "\n\n"
        f"## 5. Next Step\nReview this plan and run `sci-agent align --target . --note \"Approved\"` to unlock execution.\n"
    )
    (dest / "PLAN.md").write_text(plan_md, encoding="utf-8")
    return project_state


def approve_alignment(target_dir: Path, note: str = "Human approved plan and contract.") -> dict[str, Any]:
    """Explicit human alignment sign-off required before sci-agent executes harness, evals, and agent build."""
    p = target_dir.resolve() / ".sci-agent/project.json"
    if not p.is_file():
        raise FileNotFoundError("No draft plan found. Run `sci-agent riff` first.")
    data = json.loads(p.read_text(encoding="utf-8"))
    data["aligned"] = True
    data["aligned_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    data["alignment_note"] = note
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data
