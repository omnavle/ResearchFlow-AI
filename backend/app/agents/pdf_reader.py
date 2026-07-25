"""
agents/pdf_reader.py
----------------------
PDF READER AGENT

Job: if the user attached PDFs to this research run, perform a similarity
search in ChromaDB (scoped to those document_ids) to pull the most
relevant chunks for the question. This is the "R" (retrieval) in RAG.
"""

from app.agents.state import ResearchState
from app.services.vector_store import vector_store_service
from app.core.logging_config import get_logger

logger = get_logger(__name__)


def pdf_reader_agent(state: ResearchState) -> ResearchState:
    logger.info("PDF Reader Agent starting")

    document_ids = state.get("pdf_document_ids") or []
    log = state.get("log", [])

    if not document_ids:
        log.append("PDF Reader Agent skipped - no PDFs attached.")
        return {**state, "pdf_chunks": [], "current_agent": "pdf_reader", "log": log}

    chunks = []
    for doc_id in document_ids:
        results = vector_store_service.similarity_search(
            query=state["question"],
            k=5,
            filter={"document_id": doc_id},
        )
        for doc in results:
            chunks.append(
                {
                    "content": doc.page_content,
                    "filename": doc.metadata.get("filename", "uploaded.pdf"),
                    "document_id": doc.metadata.get("document_id"),
                }
            )

    log.append(f"PDF Reader Agent retrieved {len(chunks)} relevant chunks from {len(document_ids)} document(s).")

    return {**state, "pdf_chunks": chunks, "current_agent": "pdf_reader", "log": log}
