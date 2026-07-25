"""
api/routes_chat.py
---------------------
Simple CRUD endpoints for chat sessions/messages, used to render "chat
history" in the sidebar and let users revisit past conversations.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatSessionOut, ChatSessionCreate

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatSessionOut)
def create_chat_session(payload: ChatSessionCreate, db: Session = Depends(get_db)):
    session_row = ChatSession(id=uuid.uuid4(), title=payload.title)
    db.add(session_row)
    db.commit()
    db.refresh(session_row)
    return session_row


@router.get("", response_model=list[ChatSessionOut])
def list_chat_sessions(db: Session = Depends(get_db), limit: int = 20):
    return (
        db.query(ChatSession)
        .order_by(ChatSession.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/{session_id}", response_model=ChatSessionOut)
def get_chat_session(session_id: uuid.UUID, db: Session = Depends(get_db)):
    session_row = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session_row:
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session_row


@router.post("/{session_id}/messages", response_model=ChatSessionOut)
def add_message(session_id: uuid.UUID, role: str, content: str, db: Session = Depends(get_db)):
    session_row = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session_row:
        raise HTTPException(status_code=404, detail="Chat session not found")

    db.add(ChatMessage(id=uuid.uuid4(), session_id=session_id, role=role, content=content))
    db.commit()
    db.refresh(session_row)
    return session_row
