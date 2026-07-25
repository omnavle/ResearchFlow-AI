"""
agents/graph.py
------------------
Wires the 6 agents into a LangGraph `StateGraph`.

Flow:

    planner -> search_agent -> pdf_reader -> aggregator -> writer -> critic
                                                                 ^       |
                                                                 |       | (not approved & under revision limit)
                                                                 +-------+
                                                                         |
                                                                         v (approved)
                                                                        END

Search and PDF reading don't depend on each other's output, but LangGraph's
StateGraph runs nodes sequentially by default via edges, which keeps this
beginner-friendly and easy to trace/debug. (For real parallelism you'd fan
both out from `planner` and fan them into `aggregator` - left as a documented
extension point below.)
"""

from langgraph.graph import StateGraph, END

from app.agents.state import ResearchState
from app.agents.planner import planner_agent
from app.agents.search_agent import search_agent
from app.agents.pdf_reader import pdf_reader_agent
from app.agents.aggregator import aggregator_agent
from app.agents.writer import writer_agent
from app.agents.critic import critic_agent


def route_after_critic(state: ResearchState) -> str:
    """Conditional edge: loop back to the Writer if the Critic rejected
    the draft (and we haven't hit the revision cap), otherwise finish."""
    return END if state.get("approved") else "writer"


def build_research_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_agent)
    graph.add_node("search", search_agent)
    graph.add_node("pdf_reader", pdf_reader_agent)
    graph.add_node("aggregator", aggregator_agent)
    graph.add_node("writer", writer_agent)
    graph.add_node("critic", critic_agent)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "search")
    # NOTE (extension point): to run search + pdf_reader in true parallel,
    # replace the two edges below with two edges from "planner" directly,
    # and have "aggregator" wait on both via graph.add_edge from each.
    graph.add_edge("search", "pdf_reader")
    graph.add_edge("pdf_reader", "aggregator")
    graph.add_edge("aggregator", "writer")
    graph.add_edge("writer", "critic")
    graph.add_conditional_edges("critic", route_after_critic, {"writer": "writer", END: END})

    return graph.compile()


# Compiled once at import time and reused across requests.
research_graph = build_research_graph()
