"""Explanatory Demo: Full Problem -> Riff -> Alignment Gate -> Execute (Harness + Evals + Agent Forge).

Run with: `uv run python examples/explanatory_demo.py`
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from sci_agent import approve_alignment, execute_aligned_plan, get_working_context, riff_and_create_plan


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "billing_triage_project"
        draft = riff_and_create_plan(
            target_dir=target,
            name="billing-fraud-triage",
            problem="Operations analysts manually triage 2,000 billing emails/day; keyword rules miss 40% of fraud-hold triggers.",
            objective="Classify billing requests accurately while never missing a mandatory fraud hold.",
            constraints=["Never leak PII or account numbers into logs.", "Human approves every hold decision."],
            acceptance=["Accuracy >= 95% on blind hold-out", "0 missed mandatory holds", "Beats baseline (McNemar p < 0.05)"],
            costly_error="missed_mandatory_fraud_hold",
            daily_volume=2000,
            latency_budget_ms=2500,
        )
        approve_alignment(target, note="Contract, architecture, and 12-step eval mode approved.")
        exec_res = execute_aligned_plan(target, tool="all", tier="repo")
        ctx = get_working_context(target)
        print(json.dumps({"draft_eval_mode": draft["eval_mode"], "execution": exec_res, "context_chars": len(ctx)}, indent=2))


if __name__ == "__main__":
    main()
