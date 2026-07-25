"""
agents/search_agent.py
------------------------
SEARCH AGENT

Job: run each sub-question from the Planner through Tavily + DuckDuckGo
and collect a deduplicated list of web results for the Aggregator to use.
"""

from app.agents.state import ResearchState
from app.services.search_tools import combined_web_search
from app.core.logging_config import get_logger

logger = get_logger(__name__)


def search_agent(state: ResearchState) -> ResearchState:
    logger.info("Search Agent starting")

    plan = state.get("plan") or [state["question"]]
    max_results = state.get("max_web_results", 5)

    all_results = []
    seen_urls = set()
    for task in plan:
        results = combined_web_search(task, max_results=max_results)
        for r in results:
            if r["url"] not in seen_urls:
                seen_urls.add(r["url"])
                all_results.append(r)

    log = state.get("log", [])
    log.append(f"Search Agent gathered {len(all_results)} unique web sources.")

    return {**state, "web_results": all_results, "current_agent": "search", "log": log}
