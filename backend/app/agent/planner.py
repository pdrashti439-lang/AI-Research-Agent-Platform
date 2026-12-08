
import json
import re

from app.agent.state import ResearchState
from app.services.ai_service import generate_ai_response


def create_fallback_plan(question: str, mode: str = "quick") -> list[str]:
    if mode == "deep":
        return [
            f"Understand the research topic: {question}",
            "Search uploaded documents for relevant evidence.",
            "Research the background and important concepts.",
            "Study the architecture and working principles.",
            "Identify practical applications and use cases.",
            "Analyze the major benefits and advantages.",
            "Investigate challenges, limitations, and security risks.",
            "Compare existing approaches and future developments."
        ]

    return [
        f"Understand the research topic: {question}",
        "Search uploaded documents for relevant evidence.",
        "Research the main concepts and working principles.",
        "Identify important applications and use cases.",
        "Summarize the benefits, challenges, and risks."
    ]


def extract_steps(response: str) -> list[str]:
    text = response.strip()

    # Remove Markdown code block markers.
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    # First try normal JSON parsing.
    try:
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end > start:
            data = json.loads(text[start:end + 1])
            raw_steps = data.get("steps", [])

            if isinstance(raw_steps, list):
                steps = []

                for item in raw_steps:
                    if isinstance(item, str):
                        value = item.strip()
                    elif isinstance(item, dict):
                        value = str(item.get("step", "")).strip()
                    else:
                        value = ""

                    if value:
                        steps.append(value)

                if steps:
                    return steps

    except (json.JSONDecodeError, AttributeError, TypeError):
        pass

    # Recover step values from malformed JSON.
    matches = re.findall(
        r'"step"\s*:\s*"((?:\\.|[^"\\])*)"',
        text
    )

    recovered_steps = []

    for match in matches:
        try:
            value = json.loads('"' + match + '"').strip()
        except json.JSONDecodeError:
            value = match.strip()

        if value:
            recovered_steps.append(value)

    if recovered_steps:
        return recovered_steps

    # Also support a simple numbered list.
    lines = re.findall(
        r"^\s*(?:\d+[.)-])\s*(.+)$",
        text,
        flags=re.MULTILINE
    )

    return [line.strip() for line in lines if line.strip()]


def create_research_plan(question: str, mode: str = "quick") -> list[str]:
    if not question or not question.strip():
        raise ValueError("Research question cannot be empty.")

    mode = mode if mode in ("quick", "deep") else "quick"

    step_limit = 5 if mode == "quick" else 8

    prompt = f"""
You are an intelligent research planning assistant.

Research question:
{question}

Research mode:
{mode}

Create exactly {step_limit} research steps.

Requirements:
1. Make every step specific to the research question.
2. Cover different aspects of the topic.
3. Include uploaded document research where relevant.
4. Include web research and evidence analysis.
5. Avoid repeating the same task.
6. Return only valid JSON.
7. Every item inside steps MUST be a plain string.
8. Do not create objects or use a "step" property.

Required format:
{{"steps":["First research step","Second research step","Third research step"]}}
"""

    try:
        response = generate_ai_response(prompt)
        steps = extract_steps(response)

        if not 3 <= len(steps) <= step_limit:
            raise ValueError(
                f"AI generated {len(steps)} steps; expected 3 to {step_limit}."
            )

        return steps

    except Exception as error:
        print(
            f"AI planner fallback activated: {error}",
            flush=True
        )
        return create_fallback_plan(question, mode)


def initialize_research_state(
    task_id: int,
    user_id: int,
    question: str,
    mode: str = "quick"
) -> ResearchState:

    plan = create_research_plan(question, mode)

    return {
        "task_id": task_id,
        "user_id": user_id,
        "question": question,
        "mode": mode,
        "research_plan": plan,
        "current_step": 0,
        "tool_results": [],
        "final_report": "",
        "status": "planning",
        "progress": 10,
        "error_message": ""
    }
