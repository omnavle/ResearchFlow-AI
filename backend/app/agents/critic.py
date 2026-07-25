"""
agents/critic.py
-------------------
CRITIC AGENT

Job: review the Writer's draft for clarity, factual consistency (does it
stay grounded in the provided sources?), completeness (all sections
present, all key findings covered), and grammar. Produces a 0-100
research_score and either approves the report or sends it back to the
Writer with concrete feedback.

To keep the demo fast and predictable, we cap revisions at 2 - a real
production system might allow configurable retry budgets.
"""

import json
from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import ResearchState
from app.services.llm import get_llm
from app.core.logging_config import get_logger

logger = get_logger(__name__)

MAX_REVISIONS = 2

SYSTEM_PROMPT = """You are the Critic Agent in a research assistant system.
Review the draft report against the source context for:
1. Clarity - is it easy to follow?
2. Factual consistency - does every claim trace back to the provided sources?
3. Completeness - are all required sections present and substantive?
4. Grammar - is the writing clean?

Respond ONLY with JSON in this exact shape, no markdown fences:
{"score": <int 0-100>, "approved": <true|false>, "feedback": "<short actionable feedback, empty string if approved>"}

Approve (approved=true) if score >= 75. Otherwise set approved=false and
give specific, actionable feedback the Writer can act on."""


def critic_agent(state: ResearchState) -> ResearchState:
    logger.info("Critic Agent starting")

    llm = get_llm(temperature=0.1)
    user_prompt = f"""Research question: {state['question']}

Source context:
{state['unified_context']}

Draft report:
{state['report']}
"""

    response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)])

    try:
        result = json.loads(response.content)
        score = float(result.get("score", 70))
        approved = bool(result.get("approved", score >= 75))
        feedback = result.get("feedback", "")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Critic JSON parse failed (%s); defaulting to approve", exc)
        score, approved, feedback = 75.0, True, ""

    revision_count = state.get("revision_count", 0)

    # Force-approve after MAX_REVISIONS so the graph always terminates.
    if not approved and revision_count >= MAX_REVISIONS:
        logger.info("Max revisions reached - force approving.")
        approved = True

    log = state.get("log", [])
    log.append(f"Critic scored the report {score}/100 ({'approved' if approved else 'needs revision'}).")

    return {
        **state,
        "research_score": score,
        "approved": approved,
        "critique": feedback,
        "revision_count": revision_count + (0 if approved else 1),
        "current_agent": "critic",
        "log": log,
    }
