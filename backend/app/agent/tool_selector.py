
def select_tool(research_step: str) -> str:
    """
    Select a suitable tool based on the research step.
    This is an initial rule-based selector.
    """

    step = research_step.lower()

    if any(word in step for word in [
        "calculate", "calculation", "percentage", "average"
    ]):
        return "calculator"

    if any(word in step for word in [
        "uploaded document", "document", "pdf", "file"
    ]):
        return "document_search"

    if any(word in step for word in [
        "read webpage", "open webpage", "extract webpage"
    ]):
        return "read_page"

    if any(word in step for word in [
        "find", "search", "information", "sources",
        "applications", "benefits", "challenges"
    ]):
        return "web_search"

    return "web_search"
