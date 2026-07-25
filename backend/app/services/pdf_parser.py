"""
services/pdf_parser.py
------------------------
Extracts text from PDFs with PyMuPDF (`fitz`) and splits it into overlapping
chunks suitable for embedding. Chunking with overlap avoids cutting a
sentence/idea in half at a chunk boundary, which improves retrieval quality.
"""

import uuid
from typing import List, Dict, Any

import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.logging_config import get_logger

logger = get_logger(__name__)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def extract_text_from_pdf(file_path: str) -> str:
    """Read every page of a PDF and concatenate its text."""
    text_parts = []
    with fitz.open(file_path) as doc:
        for page_number, page in enumerate(doc, start=1):
            page_text = page.get_text("text")
            if page_text.strip():
                text_parts.append(f"[Page {page_number}]\n{page_text}")
    full_text = "\n\n".join(text_parts)
    logger.info("Extracted %d characters from %s", len(full_text), file_path)
    return full_text


def chunk_pdf_text(text: str, filename: str) -> tuple[List[str], List[Dict[str, Any]]]:
    """Split extracted PDF text into chunks + build matching metadata
    (document_id, filename, chunk_index) for storage in ChromaDB."""
    document_id = str(uuid.uuid4())
    chunks = splitter.split_text(text)

    metadatas = [
        {
            "document_id": document_id,
            "filename": filename,
            "chunk_index": idx,
            "source_type": "pdf",
        }
        for idx in range(len(chunks))
    ]
    return chunks, metadatas
