"""
services/vector_store.py
-------------------------
Wraps ChromaDB + HuggingFace `all-MiniLM-L6-v2` embeddings behind a small,
easy-to-use class. This is what powers RAG over uploaded PDFs.

Why all-MiniLM-L6-v2? It's small (~80MB), fast on CPU, and good enough for
semantic search over document chunks - a solid free/beginner-friendly choice.
"""

from typing import List, Dict, Any
import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class VectorStoreService:
    """Thin wrapper around a persistent Chroma collection."""

    def __init__(self):
        logger.info("Loading HuggingFace embedding model: %s", settings.EMBEDDING_MODEL)
        self.embeddings = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)

        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.store = Chroma(
            client=self.client,
            collection_name="research_documents",
            embedding_function=self.embeddings,
        )

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]]) -> List[str]:
        """Embed and persist a batch of text chunks. Returns Chroma doc ids."""
        docs = [Document(page_content=t, metadata=m) for t, m in zip(texts, metadatas)]
        ids = self.store.add_documents(docs)
        logger.info("Added %d chunks to vector store", len(docs))
        return ids

    def similarity_search(self, query: str, k: int = 5, filter: Dict[str, Any] | None = None) -> List[Document]:
        """Return the top-k most relevant chunks for a query, optionally
        filtered (e.g. by document_id) so a research run only pulls context
        from the PDFs the user actually attached."""
        return self.store.similarity_search(query, k=k, filter=filter)


# Singleton instance - the embedding model is expensive to load, so we
# only want one copy of it in memory per process.
vector_store_service = VectorStoreService()
