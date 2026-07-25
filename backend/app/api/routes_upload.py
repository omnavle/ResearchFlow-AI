"""
api/routes_upload.py
-----------------------
Handles PDF uploads: saves the file, extracts text with PyMuPDF, chunks it,
embeds it with HuggingFace, and stores it in ChromaDB. Returns a
`document_id` the frontend later attaches to a research request so the
PDF Reader Agent can retrieve from it.
"""

import os
import uuid

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import settings
from app.services.pdf_parser import extract_text_from_pdf, chunk_pdf_text
from app.services.vector_store import vector_store_service
from app.core.logging_config import get_logger

router = APIRouter(prefix="/api/upload", tags=["upload"])
logger = get_logger(__name__)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


@router.post("")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_MB:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_MB}MB limit")

    safe_name = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_name)
    with open(file_path, "wb") as f:
        f.write(contents)

    try:
        text = extract_text_from_pdf(file_path)
        if not text.strip():
            raise HTTPException(status_code=422, detail="No extractable text found in PDF (is it scanned?)")

        chunks, metadatas = chunk_pdf_text(text, filename=file.filename)
        vector_store_service.add_documents(chunks, metadatas)
        document_id = metadatas[0]["document_id"]

        logger.info("Indexed %s into %d chunks (document_id=%s)", file.filename, len(chunks), document_id)

        return {
            "document_id": document_id,
            "filename": file.filename,
            "chunk_count": len(chunks),
        }
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("PDF processing failed")
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {exc}") from exc
