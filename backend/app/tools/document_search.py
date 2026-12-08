
import re
from sqlalchemy import select

from app.core.database import SessionLocal
from app.db.models import Document


STOP_WORDS = {
    "the", "and", "for", "are", "with", "that", "this",
    "from", "what", "when", "where", "which", "who",
    "how", "why", "into", "about", "their", "there",
    "have", "has", "was", "were", "will", "would",
    "could", "should", "can", "its", "use", "used",
    "explain", "find", "relevant", "information",
    "reliable", "sources", "source", "provide"
}


def extract_keywords(query: str) -> list[str]:
    words = re.findall(r"\b[a-zA-Z0-9]{2,}\b", query.lower())

    return list(dict.fromkeys(
        word for word in words
        if word not in STOP_WORDS
    ))


def create_snippet(
    content: str,
    keywords: list[str],
    max_length: int = 900
) -> str:
    content = re.sub(r"\s+", " ", content).strip()

    if not content:
        return ""

    content_lower = content.lower()

    positions = [
        content_lower.find(keyword)
        for keyword in keywords
        if content_lower.find(keyword) >= 0
    ]

    if not positions:
        return content[:max_length]

    best_position = min(positions)
    start = max(0, best_position - 250)
    end = min(len(content), start + max_length)

    snippet = content[start:end]

    if start > 0:
        snippet = "..." + snippet

    if end < len(content):
        snippet += "..."

    return snippet


def search_documents(
    query: str,
    user_id: int,
    max_results: int = 5
):
    if not query or not query.strip():
        return {
            "success": False,
            "query": query,
            "results": [],
            "error": "Search query cannot be empty."
        }

    if not user_id:
        return {
            "success": False,
            "query": query,
            "results": [],
            "error": "User ID is required."
        }

    keywords = extract_keywords(query)

    if not keywords:
        return {
            "success": False,
            "query": query,
            "results": [],
            "error": "No searchable keywords found."
        }

    max_results = max(1, min(max_results, 10))

    # Require more than one matching keyword for longer queries.
    minimum_matches = 1 if len(keywords) <= 2 else 2

    db = SessionLocal()

    try:
        documents = db.scalars(
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
        ).all()

        results = []

        for document in documents:
            content = document.extracted_text or ""

            if not content.strip():
                continue

            # Match complete words instead of partial substrings.
            content_words = set(
                re.findall(r"\b[a-zA-Z0-9]+\b", content.lower())
            )

            matched_keywords = [
                keyword
                for keyword in keywords
                if keyword in content_words
            ]

            matched_count = len(matched_keywords)
            coverage = matched_count / len(keywords)

            # Exclude documents with weak keyword coverage.
            if matched_count < minimum_matches:
                continue

            if len(keywords) > 2 and coverage < 0.40:
                continue

            content_lower = content.lower()

            occurrence_count = sum(
                len(re.findall(
                    rf"\b{re.escape(keyword)}\b",
                    content_lower
                ))
                for keyword in matched_keywords
            )

            score = (
                matched_count * 100
                + min(occurrence_count, 50)
            )

            results.append({
                "document_id": document.id,
                "filename": document.original_filename,
                "file_type": document.file_type,
                "matched_keywords": matched_keywords,
                "matched_keyword_count": matched_count,
                "query_coverage": round(coverage, 2),
                "match_count": score,
                "snippet": create_snippet(
                    content,
                    matched_keywords
                )
            })

        results.sort(
            key=lambda item: (
                item["query_coverage"],
                item["match_count"]
            ),
            reverse=True
        )

        selected_results = results[:max_results]

        return {
            "success": True,
            "query": query,
            "total_results": len(selected_results),
            "results": selected_results
        }

    finally:
        db.close()
