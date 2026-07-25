"""
Unit test for the Knowledge Aggregator Agent - it has no external
dependencies (no LLM/DB calls), which makes it the easiest node to
unit-test in isolation. Good template for testing the other agents by
mocking `get_llm`.
"""

from app.agents.aggregator import aggregator_agent


def test_aggregator_merges_web_and_pdf_sources():
    state = {
        "question": "What is RAG?",
        "web_results": [{"title": "RAG Explained", "url": "https://example.com", "content": "RAG combines retrieval and generation."}],
        "pdf_chunks": [{"content": "RAG stands for Retrieval-Augmented Generation.", "filename": "paper.pdf", "document_id": "abc"}],
        "log": [],
    }

    result = aggregator_agent(state)

    assert len(result["sources"]) == 2
    assert result["sources"][0]["source_type"] == "web"
    assert result["sources"][1]["source_type"] == "pdf"
    assert "RAG Explained" in result["unified_context"]
    assert "paper.pdf" in result["unified_context"]


def test_aggregator_handles_no_sources():
    state = {"question": "test", "web_results": [], "pdf_chunks": [], "log": []}
    result = aggregator_agent(state)
    assert result["sources"] == []
    assert "No sources" in result["unified_context"]
