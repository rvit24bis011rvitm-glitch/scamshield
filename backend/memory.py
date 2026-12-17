"""Session conversation memory (last N turns)."""
from __future__ import annotations

from typing import Any

from .config import MAX_TURNS
from .db import get_recent_turns


def get_memory_messages(session_id: str, max_turns: int | None = None, db_path: Any = None) -> list[dict[str, str]]:
    """Load recent conversation turns for a session.

    Returns messages in OpenAI Responses input format roles ('user'/'assistant')
    mapped from stored roles ('user'/'bot').
    """
    turns = MAX_TURNS if max_turns is None else max_turns
    rows = get_recent_turns(session_id=session_id, max_turns=turns, db_path=db_path)
    messages: list[dict[str, str]] = []
    for row in rows:
        role = "assistant" if row.get("role") == "bot" else "user"
        content = (row.get("content") or "").strip()
        if content:
            messages.append({"role": role, "content": content})
    return messages


def trim_messages(messages: list[dict[str, str]], max_turns: int) -> list[dict[str, str]]:
    """Pure helper: keep only the last N turns (2 messages per turn)."""
    if max_turns <= 0:
        return []
    return messages[-(max_turns * 2) :]
