"""Pydantic schemas for API requests/responses."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: Optional[str] = Field(default=None, description="Client session UUID; created if missing")
    message: str = Field(..., description="User message")


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    latency_ms: int
    message_id: int


class FeedbackRequest(BaseModel):
    message_id: int
    rating: Literal[1, -1]


class FeedbackResponse(BaseModel):
    ok: bool
    feedback_id: int


class HistoryMessage(BaseModel):
    message_id: int
    role: Literal["user", "bot"]
    content: str
    latency_ms: Optional[int] = None
    tokens_used: Optional[int] = None
    created_at: str


class HistoryResponse(BaseModel):
    session_id: str
    messages: list[HistoryMessage]


class ResetResponse(BaseModel):
    ok: bool
    session_id: str
    message: str


class ErrorResponse(BaseModel):
    detail: str
