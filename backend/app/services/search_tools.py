"""
services/search_tools.py
--------------------------
Wraps two web search providers behind one common interface:

  - Tavily: purpose-built for LLM/RAG use cases, returns clean summarized
    results. Used as the primary source (requires an API key).
  - DuckDuckGo: free, no API key required. Used as a fallback / secondary
    source so the app still works even without a Tavily key.

Both return a normalised list of dicts: {title, url, content}.
"""

from typing import List, Dict, Any

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.tools import DuckDuckGoSearchResults

from app.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)


def tavily_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    if not settings.TAVILY_API_KEY:
        logger.warning("TAVILY_API_KEY not set - skipping Tavily search")
        return []
    try:
        tool = TavilySearchResults(max_results=max_results, api_key=settings.TAVILY_API_KEY)
        raw_results = tool.invoke({"query": query})
        return [
            {
                "title": r.get("title", "Untitled"),
                "url": r.get("url", ""),
                "content": r.get("content", ""),
            }
            for r in raw_results
        ]
    except Exception as exc:  # noqa: BLE001 - we want to degrade gracefully
        logger.error("Tavily search failed: %s", exc)
        return []


def duckduckgo_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    try:
        tool = DuckDuckGoSearchResults(max_results=max_results, output_format="list")
        raw_results = tool.invoke(query)
        return [
            {
                "title": r.get("title", "Untitled"),
                "url": r.get("link", ""),
                "content": r.get("snippet", ""),
            }
            for r in raw_results
        ]
    except Exception as exc:  # noqa: BLE001
        logger.error("DuckDuckGo search failed: %s", exc)
        return []


def combined_web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Run both providers and merge/deduplicate results by URL."""
    results = tavily_search(query, max_results) + duckduckgo_search(query, max_results)
    seen_urls = set()
    unique_results = []
    for r in results:
        if r["url"] and r["url"] not in seen_urls:
            seen_urls.add(r["url"])
            unique_results.append(r)
    return unique_results[:max_results]
