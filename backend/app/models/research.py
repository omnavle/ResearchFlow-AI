"""
models/research.py
-------------------
Stores metadata about each research run: the question, the final report,
per-agent status/timings, and the sources that were used. This powers the
dashboard cards, timeline, and "research session history" feature.
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, Integer, Float, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class ResearchSession(Base):
    __tablename__ = "research_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question = Column(Text, nullable=False)
    status = Column(String(30), default="pending")  # pending|running|completed|failed
    final_report = Column(Text, nullable=True)

    # Dashboard metrics
    source_count = Column(Integer, default=0)
    word_count = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0.0)
    research_score = Column(Float, default=0.0)  # 0-100, set by Critic Agent

    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    agent_steps = relationship(
        "AgentStep", back_populates="session", cascade="all, delete-orphan"
    )
    sources = relationship(
        "Source", back_populates="session", cascade="all, delete-orphan"
    )


class AgentStep(Base):
    """One row per agent execution - powers the progress timeline UI."""

    __tablename__ = "agent_steps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("research_sessions.id"))
    agent_name = Column(String(50))  # planner|search|pdf_reader|aggregator|writer|critic
    status = Column(String(20), default="pending")  # pending|running|done|error
    summary = Column(Text, nullable=True)  # short human-readable output summary
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    session = relationship("ResearchSession", back_populates="agent_steps")


class Source(Base):
    """A citation - either a web page or an uploaded PDF chunk."""

    __tablename__ = "sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("research_sessions.id"))
    source_type = Column(String(20))  # "web" | "pdf"
    title = Column(String(500))
    url = Column(String(1000), nullable=True)
    snippet = Column(Text, nullable=True)
    extra = Column(JSON, nullable=True)

    session = relationship("ResearchSession", back_populates="sources")
