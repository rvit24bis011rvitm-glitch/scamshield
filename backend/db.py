"""SQLite database helpers for ScamShield."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import DB_PATH


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'bot')),
                content TEXT NOT NULL,
                latency_ms INTEGER,
                tokens_used INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY(session_id) REFERENCES sessions(session_id)
            );

            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK(rating IN (1, -1)),
                created_at TEXT NOT NULL,
                FOREIGN KEY(message_id) REFERENCES messages(message_id)
            );

            CREATE TABLE IF NOT EXISTS test_results (
                test_id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                expected TEXT,
                actual TEXT,
                correct INTEGER,
                latency_ms INTEGER,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_messages_session_created
                ON messages(session_id, created_at, message_id);
            """
        )
        conn.commit()
    finally:
        conn.close()


def ensure_session(session_id: str, db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT OR IGNORE INTO sessions (session_id, created_at) VALUES (?, ?)",
            (session_id, _utc_now()),
        )
        conn.commit()
    finally:
        conn.close()


def add_message(
    session_id: str,
    role: str,
    content: str,
    latency_ms: int | None = None,
    tokens_used: int | None = None,
    db_path: Path | None = None,
) -> int:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            """
            INSERT INTO messages (session_id, role, content, latency_ms, tokens_used, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session_id, role, content, latency_ms, tokens_used, _utc_now()),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def get_history(session_id: str, limit: int = 100, db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT message_id, session_id, role, content, latency_ms, tokens_used, created_at
            FROM messages
            WHERE session_id = ?
            ORDER BY message_id ASC
            LIMIT ?
            """,
            (session_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_recent_turns(session_id: str, max_turns: int, db_path: Path | None = None) -> list[dict[str, str]]:
    """Return last N user/bot turns as [{role, content}] in chronological order."""
    if max_turns <= 0:
        return []
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT role, content
            FROM messages
            WHERE session_id = ?
            ORDER BY message_id DESC
            LIMIT ?
            """,
            (session_id, max_turns * 2),
        ).fetchall()
        result = [{"role": r["role"], "content": r["content"]} for r in rows]
        result.reverse()
        return result
    finally:
        conn.close()


def add_feedback(message_id: int, rating: int, db_path: Path | None = None) -> int:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO feedback (message_id, rating, created_at) VALUES (?, ?, ?)",
            (message_id, rating, _utc_now()),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def session_exists(session_id: str, db_path: Path | None = None) -> bool:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT 1 FROM sessions WHERE session_id = ?", (session_id,)).fetchone()
        return row is not None
    finally:
        conn.close()


def reset_session(session_id: str, db_path: Path | None = None) -> None:
    """Remove session messages (keeps session row minimal) for a fresh chat."""
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
        conn.execute(
            "INSERT OR IGNORE INTO sessions (session_id, created_at) VALUES (?, ?)",
            (session_id, _utc_now()),
        )
        conn.commit()
    finally:
        conn.close()


def clear_session_messages(session_id: str, db_path: Path | None = None) -> None:
    """Delete only messages for a session (used by reset endpoint semantics)."""
    reset_session(session_id, db_path)


def save_test_result(
    query: str,
    expected: str | None,
    actual: str | None,
    correct: bool | None,
    latency_ms: int | None,
    db_path: Path | None = None,
) -> int:
    conn = get_connection(db_path)
    try:
        correct_val = None if correct is None else (1 if correct else 0)
        cur = conn.execute(
            """
            INSERT INTO test_results (query, expected, actual, correct, latency_ms, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (query, expected, actual, correct_val, latency_ms, _utc_now()),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()
