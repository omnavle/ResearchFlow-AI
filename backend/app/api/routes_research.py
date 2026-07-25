"""
api/routes_research.py
------------------------
The core research endpoints:

  POST /api/research/stream   -> kicks off the multi-agent graph and streams
                                  progress + the final report back as
                                  Server-Sent Events (SSE).
  GET  /api/research/{id}     -> fetch a completed session (report, sources,
                                  timeline) from Postgres.
  GET  /api/research          -> list past research sessions (history).
  DELETE /api/research/{id}   -> delete a research session (and its agent
                                  steps + sources) from history.
"""

import json
import time
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.research import ResearchRequest, ResearchSessionOut, ResearchSessionListOut
from app.models.research import ResearchSession, AgentStep, Source
from app.agents.graph import research_graph
from app.core.logging_config import get_logger

router = APIRouter(prefix="/api/research", tags=["research"])
logger = get_logger(__name__)

AGENT_SEQUENCE = ["planner", "search", "pdf_reader", "aggregator", "writer", "critic"]


def _sse(event: str, data: dict) -> str:
    """Format a single Server-Sent Event message."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("/stream")
async def stream_research(payload: ResearchRequest, db: Session = Depends(get_db)):
    """
    Runs the LangGraph multi-agent workflow and streams progress to the
    client in real time using SSE. The frontend's EventSource / fetch-stream
    reader consumes this to drive the progress timeline + live report view.
    """

    # 1. Create the DB row up front so we have an id to report progress against.
    session_row = ResearchSession(
        id=uuid.uuid4(),
        question=payload.question,
        status="running",
    )
    db.add(session_row)
    db.commit()
    db.refresh(session_row)

    async def event_generator():
        start_time = time.time()
        state = {
            "question": payload.question,
            "pdf_document_ids": payload.pdf_document_ids,
            "max_web_results": payload.max_web_results,
            "revision_count": 0,
            "log": [],
        }

        try:
            yield _sse("session_started", {"session_id": str(session_row.id)})

            # `stream` yields the state after each node executes, which is
            # exactly the hook we need to emit per-agent progress events.
            final_state = state
            for step_output in research_graph.stream(state):
                for node_name, node_state in step_output.items():
                    final_state = node_state
                    step_row = AgentStep(
                        session_id=session_row.id,
                        agent_name=node_name,
                        status="done",
                        summary=node_state.get("log", [])[-1] if node_state.get("log") else None,
                        started_at=datetime.utcnow(),
                        finished_at=datetime.utcnow(),
                    )
                    db.add(step_row)
                    db.commit()

                    yield _sse(
                        "agent_update",
                        {
                            "agent": node_name,
                            "summary": step_row.summary,
                            "sequence_index": AGENT_SEQUENCE.index(node_name) if node_name in AGENT_SEQUENCE else -1,
                        },
                    )

            # 2. Persist final results
            duration = time.time() - start_time
            report = final_state.get("report", "")
            sources = final_state.get("sources", [])

            session_row.status = "completed"
            session_row.final_report = report
            session_row.source_count = len(sources)
            session_row.word_count = len(report.split())
            session_row.duration_seconds = round(duration, 2)
            session_row.research_score = final_state.get("research_score", 0.0)
            session_row.completed_at = datetime.utcnow()

            for s in sources:
                db.add(
                    Source(
                        session_id=session_row.id,
                        source_type=s["source_type"],
                        title=s["title"],
                        url=s.get("url"),
                        snippet=s.get("snippet"),
                    )
                )
            db.commit()

            yield _sse(
                "completed",
                {
                    "session_id": str(session_row.id),
                    "report": report,
                    "word_count": session_row.word_count,
                    "source_count": session_row.source_count,
                    "duration_seconds": session_row.duration_seconds,
                    "research_score": session_row.research_score,
                },
            )

        except Exception as exc:  # noqa: BLE001 - stream errors to the client
            logger.exception("Research pipeline failed")
            session_row.status = "failed"
            db.commit()
            yield _sse("error", {"message": str(exc)})

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/{session_id}", response_model=ResearchSessionOut)
def get_research_session(session_id: uuid.UUID, db: Session = Depends(get_db)):
    session_row = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session_row:
        raise HTTPException(status_code=404, detail="Research session not found")
    return session_row


@router.get("", response_model=list[ResearchSessionListOut])
def list_research_sessions(db: Session = Depends(get_db), limit: int = 20):
    return (
        db.query(ResearchSession)
        .order_by(ResearchSession.created_at.desc())
        .limit(limit)
        .all()
    )


@router.delete("/{session_id}", status_code=204)
def delete_research_session(session_id: uuid.UUID, db: Session = Depends(get_db)):
    """Deletes a research session from history. Cascades to its agent
    steps and sources thanks to the `cascade="all, delete-orphan"` set on
    the ORM relationships in models/research.py."""
    session_row = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session_row:
        raise HTTPException(status_code=404, detail="Research session not found")

    db.delete(session_row)
    db.commit()
    logger.info("Deleted research session %s", session_id)
    return None
