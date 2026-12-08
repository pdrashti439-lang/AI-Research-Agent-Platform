
from typing import Any, TypedDict


class ResearchState(TypedDict, total=False):
    task_id: int
    user_id: int
    question: str
    mode: str
    research_plan: list[str]
    current_step: int
    tool_results: list[dict[str, Any]]
    final_report: str
    status: str
    progress: int
    error_message: str
