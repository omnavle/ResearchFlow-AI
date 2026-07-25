"""
agents/writer.py
-------------------
WRITER AGENT

Job: turn the unified context into a well-structured Markdown research
report with the sections the frontend's report viewer expects:
Executive Summary, Key Findings, Detailed Analysis, References, Conclusion.

If the Critic Agent requests a revision, this agent is called again with
the critique appended to its prompt so it can fix the specific issues.
"""

from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import ResearchState
from app.services.llm import get_llm
from app.core.logging_config import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are the Writer Agent in a research assistant system.
Write a clear, well-organised Markdown research report that answers the
user's question using ONLY the provided source context. Cite sources
inline using their bracket tags (e.g. [W1], [P2]) exactly as given in the
context.

The report MUST use these exact top-level Markdown headings, in this order:

# Executive Summary
# Key Findings
# Detailed Analysis
# References
# Conclusion

- Executive Summary: 2-4 sentence high-level answer.
- Key Findings: bullet list of the most important facts, each with a citation.
- Detailed Analysis: several paragraphs of deeper discussion, with citations.
- References: a numbered list mapping each citation tag to its title/URL.
- Conclusion: brief wrap-up and any caveats/limitations.

Be factual. If the context does not cover something, say so rather than
inventing information."""


def writer_agent(state: ResearchState) -> ResearchState:
    logger.info("Writer Agent starting (revision #%s)", state.get("revision_count", 0))

    llm = get_llm(temperature=0.4)

    user_prompt = f"""Research question: {state['question']}

Source context:
{state['unified_context']}
"""

    if state.get("critique"):
        user_prompt += f"\n\nThe previous draft was reviewed and needs revision. Critic feedback:\n{state['critique']}\nPlease address every point above in the new draft."

    response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)])
    report = response.content

    log = state.get("log", [])
    log.append(f"Writer Agent produced a {len(report.split())}-word draft.")

    return {**state, "report": report, "current_agent": "writer", "log": log}
