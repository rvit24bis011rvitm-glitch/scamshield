"""Builds the system prompt by loading prompt + knowledge at runtime."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .config import KNOWLEDGE_PATH, PROMPT_PATH


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return ""


def load_system_prompt() -> str:
    """Load the base system prompt from file (runtime)."""
    text = _read_text(PROMPT_PATH)
    if not text:
        # Safe fallback; the real prompt should live in prompts/system_prompt.txt.
        return (
            "You are ScamShield, a calm UPI safety assistant for India. "
            "Only help with UPI fraud/payment scams, suspicious messages/links/calls, "
            "fake news or offers about UPI/banking, and how to report. Refuse out-of-scope requests. "
            "Never ask for UPI PIN/OTP/password/card/account details. "
            "If money is lost, say first: call 1930, report at https://cybercrime.gov.in, contact the bank immediately. "
            "If answer is not in knowledge, say so. Never guess. Never declare anything guaranteed safe."
        )
    return text


def load_knowledge() -> str:
    """Load knowledge base from markdown file (runtime)."""
    text = _read_text(KNOWLEDGE_PATH)
    if not text:
        return "(Knowledge base is missing. Do not guess; say you don't know based on available knowledge.)"
    return text


def build_system_instructions() -> str:
    """Combine system prompt and knowledge for the model.

    Knowledge is injected at runtime so edits to data/knowledge.md work without code changes.
    """
    prompt = load_system_prompt()
    knowledge = load_knowledge()
    return (
        f"{prompt}\n\n"
        "## KNOWLEDGE BASE (from data/knowledge.md; use only this for factual claims)\n"
        f"{knowledge}\n\n"
        "## REMINDER\n"
        "If the user asks for something not covered by the knowledge base or outside scope, follow the safety rules. "
        "Never guess. Never ask for secrets. Preserve 1930 and links when advising."
    )
