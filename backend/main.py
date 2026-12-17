"""FastAPI backend for ScamShield India."""
from __future__ import annotations

import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import FRONTEND_DIR
from .db import (
    add_feedback,
    add_message,
    ensure_session,
    get_history,
    init_db,
    reset_session,
    session_exists,
)
from .masking import mask_text
from .memory import get_memory_messages
from .openai_client import OpenAIClientError, generate_reply
from .prompt_builder import build_system_instructions
from .schemas import (
    ChatRequest,
    ChatResponse,
    ErrorResponse,
    FeedbackRequest,
    FeedbackResponse,
    HistoryMessage,
    HistoryResponse,
    ResetResponse,
)

app = FastAPI(title="ScamShield India", version="0.1.0")

# Local dev convenience; frontend is also served by this app.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.exception_handler(RequestValidationError)
async def _validation_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    # Return clear, user-safe messages for common input issues.
    for err in exc.errors():
        loc = err.get("loc", ())
        if loc and loc[-1] == "message":
            return JSONResponse(status_code=400, content={"detail": "Message cannot be empty."})
    return JSONResponse(status_code=400, content={"detail": "Invalid request."})


@app.exception_handler(HTTPException)
async def _http_handler(_request: Request, exc: HTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else "Request failed."
    return JSONResponse(status_code=exc.status_code, content={"detail": detail})


@app.exception_handler(Exception)
async def _unhandled_handler(_request: Request, _exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "Something went wrong. Please try again."})


def _new_session_id() -> str:
    return str(uuid.uuid4())


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse, responses={400: {"model": ErrorResponse}, 429: {"model": ErrorResponse}, 502: {"model": ErrorResponse}, 504: {"model": ErrorResponse}})
def chat(req: ChatRequest) -> ChatResponse:
    raw_message = (req.message or "").strip()
    if not raw_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty. Please type a message.")

    # Limit input size to avoid abuse / huge payloads.
    if len(raw_message) > 4000:
        raise HTTPException(status_code=400, detail="Message is too long. Please shorten it and try again.")

    session_id = (req.session_id or "").strip() or _new_session_id()
    # Basic UUID validation when client provides one.
    try:
        uuid.UUID(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid session_id.") from exc

    ensure_session(session_id)

    # Mask PII before sending to OpenAI and before logging.
    user_message = mask_text(raw_message)

    # Store the user message first.
    add_message(session_id=session_id, role="user", content=user_message)

    # Build prompt + memory. Memory is loaded from DB (includes the message we just stored).
    system_instructions = build_system_instructions()
    messages = get_memory_messages(session_id=session_id)

    start = time.perf_counter()
    try:
        result = generate_reply(system_instructions=system_instructions, messages=messages)
    except OpenAIClientError as e:
        # Map known errors to clear HTTP statuses.
        msg = str(e)
        status = 502
        if "timed out" in msg.lower():
            status = 504
        elif "rate-limited" in msg.lower():
            status = 429
        elif "missing openai_api_key" in msg.lower():
            status = 500
        raise HTTPException(status_code=status, detail=msg) from e
    latency_ms = int((time.perf_counter() - start) * 1000)

    reply_text = mask_text((result.get("text") or "").strip()) or "I couldn't generate a response. Please try again."
    tokens_used = result.get("tokens_used")
    bot_message_id = add_message(
        session_id=session_id,
        role="bot",
        content=reply_text,
        latency_ms=latency_ms,
        tokens_used=tokens_used if isinstance(tokens_used, int) else None,
    )

    return ChatResponse(session_id=session_id, reply=reply_text, latency_ms=latency_ms, message_id=bot_message_id)


@app.get("/api/history/{session_id}", response_model=HistoryResponse, responses={400: {"model": ErrorResponse}})
def history(session_id: str) -> HistoryResponse:
    try:
        uuid.UUID(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid session_id.") from exc
    if not session_exists(session_id):
        # Return empty history for unknown sessions (keeps UI simple).
        return HistoryResponse(session_id=session_id, messages=[])
    rows = get_history(session_id=session_id)
    messages = [HistoryMessage(**row) for row in rows]
    return HistoryResponse(session_id=session_id, messages=messages)


@app.post("/api/feedback", response_model=FeedbackResponse, responses={400: {"model": ErrorResponse}})
def feedback(req: FeedbackRequest) -> FeedbackResponse:
    try:
        feedback_id = add_feedback(message_id=req.message_id, rating=req.rating)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Could not save feedback. Check message_id.") from exc
    return FeedbackResponse(ok=True, feedback_id=feedback_id)


@app.post("/api/reset/{session_id}", response_model=ResetResponse, responses={400: {"model": ErrorResponse}})
def reset(session_id: str) -> ResetResponse:
    try:
        uuid.UUID(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid session_id.") from exc
    reset_session(session_id)
    return ResetResponse(ok=True, session_id=session_id, message="Chat reset.")


# Serve frontend (static) if present.
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def index() -> FileResponse:
    index_path = FRONTEND_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend not found.")
    return FileResponse(str(index_path))
