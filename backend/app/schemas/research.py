"""
schemas/research.py
--------------------
Pydantic models used for request/response validation on the research
endpoints. Keeping these separate from the SQLAlchemy models (models/research.py)
is a deliberate best practice: DB schema and API contract can evolve
independently.
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000, description="The research question")
    session_id: Optional[UUID] = Field(None, description="Existing chat session to attach this run to")
    pdf_document_ids: List[str] = Field(default_factory=list, description="IDs of previously uploaded PDFs to use as context")
    max_web_results: int = Field(5, ge=1, le=15)


class SourceOut(BaseModel):
    id: UUID
    source_type: str
    title: str
    url: Optional[str] = None
    snippet: Optional[str] = None

    class Config:
        from_attributes = True


class AgentStepOut(BaseModel):
    agent_name: str
    status: str
    summary: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ResearchSessionOut(BaseModel):
    id: UUID
    question: str
    status: str
    final_report: Optional[str] = None
    source_count: int
    word_count: int
    duration_seconds: float
    research_score: float
    created_at: datetime
    completed_at: Optional[datetime] = None
    agent_steps: List[AgentStepOut] = []
    sources: List[SourceOut] = []

    class Config:
        from_attributes = True


class ResearchSessionListOut(BaseModel):
    id: UUID
    question: str
    status: str
    research_score: float
    created_at: datetime

    class Config:
        from_attributes = True
