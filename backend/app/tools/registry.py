
from app.tools.calculator import calculate
from app.tools.web_search import search_web
from app.tools.read_page import read_page
from app.tools.document_search import search_documents


def web_search_tool():
    return {
        "name": "web_search",
        "description": "Search the internet for relevant information.",
        "function": search_web
    }


def read_page_tool():
    return {
        "name": "read_page",
        "description": "Read and extract useful content from a webpage.",
        "function": read_page
    }


def calculator_tool():
    return {
        "name": "calculator",
        "description": "Perform mathematical calculations.",
        "function": calculate
    }


def document_search_tool():
    return {
        "name": "document_search",
        "description": "Search uploaded documents for relevant information.",
        "function": search_documents
    }


AVAILABLE_TOOLS = {
    "web_search": web_search_tool,
    "read_page": read_page_tool,
    "calculator": calculator_tool,
    "document_search": document_search_tool
}


def get_available_tools():
    return [
        tool_function()
        for tool_function in AVAILABLE_TOOLS.values()
    ]


def execute_tool(tool_name: str, **kwargs):
    if tool_name not in AVAILABLE_TOOLS:
        raise ValueError("Tool is not available.")

    tool = AVAILABLE_TOOLS[tool_name]()
    function = tool.get("function")

    if function is None:
        raise NotImplementedError(
            f"{tool_name} is not implemented yet."
        )

    return function(**kwargs)
