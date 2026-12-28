"""sci-agent: Scientific AI Engineering Control Plane (CLI + MCP)."""

from sci_agent.orchestrator import execute_aligned_plan, get_working_context
from sci_agent.planner import approve_alignment, recommend_architecture, riff_and_create_plan

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "approve_alignment",
    "execute_aligned_plan",
    "get_working_context",
    "recommend_architecture",
    "riff_and_create_plan",
]
