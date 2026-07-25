"""
agents/planner.py
-------------------
PLANNER AGENT

Job: read the user's research question and break it down into a short list
of concrete sub-questions / search tasks. This gives the Search Agent
focused queries instead of one vague question, which noticeably improves
the quality of retrieved sources.
"""

import json
from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import ResearchState
from app.services.llm import get_llm
from app.core.logging_config import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are the Planner Agent in a research assistant system.
Given a research question, break it into 3-5 focused sub-questions that,
together, would fully answer the original question.

Respond ONLY with a JSON array of strings, e.g.:
["sub-question 1", "sub-question 2", "sub-question 3"]
No prose, no markdown fences - just the JSON array."""


def planner_agent(state: ResearchState) -> ResearchState:
    logger.info("Planner Agent starting for question: %s", state["question"])

    llm = get_llm(temperature=0.2)
    response = llm.invoke(
        [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=state["question"])]
    )

    try:
        plan = json.loads(response.content)
        if not isinstance(plan, list):
            raise ValueError("Planner did not return a list")
    except Exception as exc:  # noqa: BLE001 - fall back gracefully
        logger.warning("Planner JSON parse failed (%s); using question as single task", exc)
        plan = [state["question"]]

    log = state.get("log", [])
    log.append(f"Planner created {len(plan)} research tasks.")

    return {**state, "plan": plan, "current_agent": "planner", "log": log}
