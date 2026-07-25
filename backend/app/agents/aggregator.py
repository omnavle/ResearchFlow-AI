"""
agents/aggregator.py
-----------------------
KNOWLEDGE AGGREGATOR AGENT

Job: merge web search results and PDF chunks into a single, clearly
labelled "unified context" string that the Writer Agent will use as its
source material. It also builds the flat `sources` list used for citations
and the dashboard "Sources" count.

This agent is intentionally simple (no LLM call) - it's a deterministic
formatting/merging step, which keeps the pipeline fast and cheap.
"""

from app.agents.state import ResearchState
from app.core.logging_config import get_logger

logger = get_logger(__name__)


def aggregator_agent(state: ResearchState) -> ResearchState:
    logger.info("Knowledge Aggregator starting")

    web_results = state.get("web_results", [])
    pdf_chunks = state.get("pdf_chunks", [])

    context_parts = []
    sources = []

    if web_results:
        context_parts.append("## Web Sources\n")
        for i, r in enumerate(web_results, start=1):
            context_parts.append(f"[W{i}] {r['title']} ({r['url']})\n{r['content']}\n")
            sources.append(
                {
                    "source_type": "web",
                    "title": r["title"],
                    "url": r["url"],
                    "snippet": (r["content"] or "")[:300],
                }
            )

    if pdf_chunks:
        context_parts.append("\n## Uploaded Document Sources\n")
        for i, c in enumerate(pdf_chunks, start=1):
            context_parts.append(f"[P{i}] {c['filename']}\n{c['content']}\n")
            sources.append(
                {
                    "source_type": "pdf",
                    "title": c["filename"],
                    "url": None,
                    "snippet": c["content"][:300],
                }
            )

    unified_context = "\n".join(context_parts) if context_parts else "No sources were found."

    log = state.get("log", [])
    log.append(f"Aggregator merged {len(sources)} total sources into unified context.")

    return {
        **state,
        "unified_context": unified_context,
        "sources": sources,
        "current_agent": "aggregator",
        "log": log,
    }
