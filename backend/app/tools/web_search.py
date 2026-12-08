
import re
from ddgs import DDGS


STOP_WORDS = {
    "the", "and", "for", "with", "from", "that", "this",
    "what", "when", "where", "which", "about", "into",
    "their", "there", "these", "those", "your", "have",
    "will", "would", "could", "should", "explain", "research",
    "find", "information", "using", "reliable", "sources"
}


def create_search_queries(query: str) -> list[str]:
    """Create focused search queries from a research question."""
    query = re.sub(r"\s+", " ", query).strip()

    if not query:
        return []

    words = [
        word for word in re.findall(r"[a-zA-Z0-9-]+", query.lower())
        if word not in STOP_WORDS and len(word) > 2
    ]

    queries = [query]

    if len(words) > 6:
        focused = " ".join(words[:8])
        if focused.lower() != query.lower():
            queries.append(focused)

    return queries[:2]


def search_web(query: str, max_results: int = 4) -> dict:
    """Search the web and return normalized research evidence."""
    if not isinstance(query, str) or not query.strip():
        return {
            "success": False,
            "query": query,
            "total_results": 0,
            "results": [],
            "error": "Search query cannot be empty."
        }

    max_results = max(1, min(int(max_results), 10))
    collected = []
    seen_urls = set()
    errors = []

    try:
        with DDGS() as ddgs:
            for search_query in create_search_queries(query):
                try:
                    items = ddgs.text(
                        search_query,
                        max_results=max_results
                    )

                    for item in items or []:
                        url = item.get("href") or item.get("url")
                        title = item.get("title") or "Untitled"
                        snippet = item.get("body") or item.get("snippet") or ""

                        if not url or url in seen_urls:
                            continue

                        if not url.startswith(("http://", "https://")):
                            continue

                        seen_urls.add(url)

                        collected.append({
                            "title": str(title),
                            "url": str(url),
                            "snippet": str(snippet)
                        })

                        if len(collected) >= max_results:
                            break

                except Exception as error:
                    errors.append(str(error))

                if len(collected) >= max_results:
                    break

        if collected:
            return {
                "success": True,
                "query": query,
                "used_query": create_search_queries(query)[0],
                "total_results": len(collected),
                "results": collected[:max_results]
            }

        return {
            "success": False,
            "query": query,
            "total_results": 0,
            "results": [],
            "error": "; ".join(errors) if errors else "No search results found."
        }

    except Exception as error:
        return {
            "success": False,
            "query": query,
            "total_results": 0,
            "results": [],
            "error": str(error)
        }
