import re

from app.agent.state import ResearchState
from app.agent.tool_selector import select_tool
from app.tools.registry import execute_tool

from app.services.report_generator import generate_research_report
from app.services.task_progress import (
    update_task_progress,
    is_task_cancelled,
)


def get_current_research_step(state: ResearchState):
    plan = state.get("research_plan", [])
    current_step = state.get("current_step", 0)

    if current_step >= len(plan):
        return None

    return plan[current_step]


def complete_research_step(state: ResearchState):
    plan = state.get("research_plan", [])
    current_step = state.get("current_step", 0)

    if current_step < len(plan):
        state["current_step"] = current_step + 1

    total_steps = len(plan)

    if total_steps:
        state["progress"] = min(
            85,
            10 + int((state["current_step"] / total_steps) * 75),
        )

    if state["current_step"] >= total_steps:
        state["status"] = "ready_for_report"

    return state


def save_tool_result(
    state: ResearchState,
    step: str,
    tool_name: str,
    result: dict,
):
    state.setdefault("tool_results", []).append({
        "step": step,
        "tool": tool_name,
        "result": result,
    })


def find_latest_web_url(state: ResearchState):
    """Return the newest URL found in successful web-search results."""
    for item in reversed(state.get("tool_results", [])):
        if not isinstance(item, dict):
            continue

        result = item.get("result", {})
        if not isinstance(result, dict):
            continue

        for source in result.get("results", []):
            if isinstance(source, dict) and source.get("url"):
                return source["url"]

    return None


def run_mandatory_document_search(state: ResearchState):
    """
    Always search the current user's uploaded documents before web research.
    This does not depend on the AI-generated plan.
    """
    task_id = state.get("task_id")
    user_id = state.get("user_id")

    if task_id and is_task_cancelled(task_id):
        state["status"] = "cancelled"
        return state

    if not user_id:
        result = {
            "success": False,
            "query": "AI Research Agent Platform",
            "results": [],
            "error": "User ID is missing; document search was skipped.",
        }
    else:
        try:
            # This focused query is more likely to match the user's
            # uploaded platform project document than a long research question.
            result = execute_tool(
                "document_search",
                query="AI Research Agent Platform",
                user_id=user_id,
                max_results=5,
            )

            # If the focused project query finds nothing, try the actual
            # research question as a second search.
            if result.get("success") and not result.get("results"):
                result = execute_tool(
                    "document_search",
                    query=state.get("question", ""),
                    user_id=user_id,
                    max_results=5,
                )

        except Exception as error:
            result = {
                "success": False,
                "query": "AI Research Agent Platform",
                "results": [],
                "error": str(error),
            }

    save_tool_result(
        state,
        "Search the user's uploaded project documents",
        "document_search",
        result,
    )

    count = len(result.get("results", [])) if isinstance(result, dict) else 0
    print(
        f"Mandatory document search finished. Matching documents: {count}",
        flush=True,
    )

    return state


def read_search_webpages(state: ResearchState, step: str):
    """Read up to two webpages returned by the latest web search."""
    latest_search = None

    for item in reversed(state.get("tool_results", [])):
        if not isinstance(item, dict):
            continue
        if item.get("tool") == "web_search":
            latest_search = item.get("result", {})
            break

    if not isinstance(latest_search, dict):
        return

    sources = latest_search.get("results", [])
    if not isinstance(sources, list):
        return

    seen_urls = set()
    pages_read = 0

    for source in sources:
        task_id = state.get("task_id")
        if task_id and is_task_cancelled(task_id):
            state["status"] = "cancelled"
            return

        if pages_read >= 2:
            break

        if not isinstance(source, dict):
            continue

        url = source.get("url")
        if not url or url in seen_urls:
            continue

        seen_urls.add(url)

        try:
            page = execute_tool("read_page", url=url)

            if not isinstance(page, dict) or not page.get("success"):
                print(
                    f"Webpage could not be read: {url}",
                    flush=True,
                )
                continue

            title = page.get("title") or source.get("title") or url
            content = str(page.get("content") or "").strip()

            if not content:
                continue

            normalized_result = {
                "success": True,
                "url": url,
                "results": [{
                    "title": title,
                    "url": url,
                    "snippet": content[:1500],
                }],
            }

            save_tool_result(
                state,
                f"Read webpage: {title}",
                "read_page",
                normalized_result,
            )

            pages_read += 1
            print(f"Successfully read webpage: {title}", flush=True)

        except Exception as error:
            print(f"Webpage reading error: {error}", flush=True)


def extract_calculation_expression(question: str, step: str):
    """Extract a simple explicit arithmetic expression."""
    combined_text = f"{question} {step}"

    pattern = (
        r"(?<![\w.])"
        r"\d+(?:\.\d+)?"
        r"(?:\s*(?:\+|-|\*|/|%|\*\*)\s*\d+(?:\.\d+)?)+"
        r"(?![\w.])"
    )

    matches = re.findall(pattern, combined_text)
    return matches[0].strip() if matches else None


def execute_current_step(state: ResearchState):
    task_id = state.get("task_id")

    if task_id and is_task_cancelled(task_id):
        state["status"] = "cancelled"
        return state

    step = get_current_research_step(state)

    if step is None:
        state["status"] = "ready_for_report"
        return state

    tool_name = select_tool(step)
    question = state.get("question", "")
    user_id = state.get("user_id")

    print(f"\nStarting step: {step}", flush=True)
    print(f"Selected tool: {tool_name}", flush=True)

    result = {
        "success": False,
        "error": "The selected tool could not complete the step.",
    }

    try:
        if tool_name == "web_search":
            result = execute_tool(
                "web_search",
                query=f"{question} {step}",
                max_results=4,
            )

            save_tool_result(state, step, "web_search", result)

            if result.get("success"):
                print(
                    "Web search completed. Reading useful webpages...",
                    flush=True,
                )
                read_search_webpages(state, step)

        elif tool_name == "document_search":
            # The mandatory document search already ran before the plan.
            # Do not repeat an identical document search for a plan step.
            existing_document_search = any(
                isinstance(item, dict)
                and item.get("tool") == "document_search"
                for item in state.get("tool_results", [])
            )

            if existing_document_search:
                result = {
                    "success": True,
                    "query": question,
                    "results": [],
                    "message": (
                        "Uploaded documents were already searched "
                        "at the start of this task."
                    ),
                }
            else:
                result = execute_tool(
                    "document_search",
                    query=question,
                    user_id=user_id,
                    max_results=5,
                )
                save_tool_result(state, step, "document_search", result)

        elif tool_name == "read_page":
            url = find_latest_web_url(state)

            if url:
                page = execute_tool("read_page", url=url)

                if page.get("success"):
                    result = {
                        "success": True,
                        "url": url,
                        "results": [{
                            "title": page.get("title") or url,
                            "url": url,
                            "snippet": str(page.get("content") or "")[:1500],
                        }],
                    }
                else:
                    result = page
            else:
                result = {
                    "success": False,
                    "error": "No webpage URL is available to read.",
                }

            save_tool_result(state, step, "read_page", result)

        elif tool_name == "calculator":
            expression = extract_calculation_expression(question, step)

            if expression:
                result = execute_tool(
                    "calculator",
                    expression=expression,
                )
            else:
                result = {
                    "success": False,
                    "error": (
                        "No explicit arithmetic expression was found. "
                        "Calculator execution was skipped."
                    ),
                }

            save_tool_result(state, step, "calculator", result)

        else:
            result = {
                "success": False,
                "error": "Unknown tool selected.",
            }
            save_tool_result(state, step, tool_name, result)

    except Exception as error:
        result = {
            "success": False,
            "error": str(error),
        }
        save_tool_result(state, step, tool_name, result)

    print("Tool success:", result.get("success"), flush=True)

    if task_id and is_task_cancelled(task_id):
        state["status"] = "cancelled"
        return state

    if not result.get("success"):
        print(
            f"Tool warning: {result.get('error', 'Unknown error')}",
            flush=True,
        )

    state["error_message"] = ""
    complete_research_step(state)

    if task_id:
        update_task_progress(
            task_id=task_id,
            status="running",
            progress=state.get("progress", 10),
        )

    if state["status"] != "ready_for_report":
        state["status"] = "researching"

    print(f"Research progress: {state.get('progress', 0)}%", flush=True)
    return state


def run_research_agent(state: ResearchState):
    task_id = state.get("task_id")
    state["status"] = "researching"

    if task_id:
        if is_task_cancelled(task_id):
            state["status"] = "cancelled"
            return state

        update_task_progress(
            task_id=task_id,
            status="running",
            progress=10,
        )

    # Important: run document search before the AI-generated plan.
    state = run_mandatory_document_search(state)

    if state.get("status") == "cancelled":
        return state

    while state.get("current_step", 0) < len(
        state.get("research_plan", [])
    ):
        state = execute_current_step(state)

        if state.get("status") == "cancelled":
            print("Research cancelled.", flush=True)
            return state

    if task_id and is_task_cancelled(task_id):
        state["status"] = "cancelled"
        return state

    print("\nAll research steps completed.", flush=True)
    print(
        "Analyzing collected evidence and generating report...",
        flush=True,
    )

    state["status"] = "generating_report"
    state["progress"] = 90

    if task_id:
        update_task_progress(
            task_id=task_id,
            status="running",
            progress=90,
        )

    try:
        report = generate_research_report(state)

        if task_id and is_task_cancelled(task_id):
            state["status"] = "cancelled"
            return state

        if not report or not report.strip():
            raise ValueError("The generated report is empty.")

        state["final_report"] = report
        state["status"] = "completed"
        state["progress"] = 100
        state["error_message"] = ""

        print(
            "AI research report generated successfully!",
            flush=True,
        )

    except Exception as error:
        state["status"] = "failed"
        state["error_message"] = str(error)
        print(f"Report generation failed: {error}", flush=True)

    return state