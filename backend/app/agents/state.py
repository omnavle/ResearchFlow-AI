"""
agents/state.py
-----------------
Defines the shared `ResearchState` that flows through every node of the
LangGraph graph. Think of it as a shared notebook: each agent reads what
previous agents wrote and adds its own contribution.
"""

from typing import TypedDict, List, Dict, Any, Optional


class ResearchState(TypedDict, total=False):
    # --- Input ---
    question: str
    pdf_document_ids: List[str]
    max_web_results: int

    # --- Planner output ---
    plan: List[str]            # ordered list of sub-questions / research tasks

    # --- Search Agent output ---
    web_results: List[Dict[str, Any]]  # [{title, url, content}]

    # --- PDF Reader Agent output ---
    pdf_chunks: List[Dict[str, Any]]   # [{content, filename, document_id}]

    # --- Knowledge Aggregator output ---
    unified_context: str
    sources: List[Dict[str, Any]]      # merged web + pdf citations

    # --- Writer output ---
    report: str

    # --- Critic output ---
    critique: Optional[str]
    research_score: float
    approved: bool
    revision_count: int

    # --- Progress tracking (consumed by the SSE stream / DB) ---
    current_agent: str
    log: List[str]
