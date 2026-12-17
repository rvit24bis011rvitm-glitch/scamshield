"""OpenAI-compatible Chat Completions client wrapper."""
from __future__ import annotations

import os
from typing import Any

from openai import APIConnectionError, APITimeoutError, OpenAI, RateLimitError

from .config import OPENAI_API_KEY, OPENAI_MODEL, REQUEST_TIMEOUT_SECONDS


class OpenAIClientError(RuntimeError):
    """User-safe error for AI client failures."""


def _get_client() -> OpenAI:
    api_key = (os.getenv("OPENAI_API_KEY") or OPENAI_API_KEY or "").strip()
    if not api_key:
        raise OpenAIClientError("Server is missing OPENAI_API_KEY. Set it in .env.")
    base_url = (os.getenv("OPENAI_BASE_URL") or "").strip() or None
    return OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )


def generate_reply(system_instructions: str, messages: list[dict[str, str]]) -> dict[str, Any]:
    """Call Chat Completions and return reply text + token usage.

    `messages` should be a list of {"role": "user"|"assistant", "content": "..."}.
    """
    client = _get_client()
    model = (os.getenv("OPENAI_MODEL") or OPENAI_MODEL or "").strip()
    if not model:
        raise OpenAIClientError("Server is missing OPENAI_MODEL. Set it in .env.")

    chat_messages: list[dict[str, str]] = [
        {"role": "system", "content": system_instructions},
        *messages,
    ]

    try:
        response = client.chat.completions.create(
            model=model,
            messages=chat_messages,
            max_tokens=450,
        )
    except APITimeoutError as e:
        raise OpenAIClientError("The AI service timed out. Please try again.") from e
    except RateLimitError as e:
        raise OpenAIClientError("The AI service is rate-limited right now. Please wait a moment and try again.") from e
    except APIConnectionError as e:
        raise OpenAIClientError("Could not connect to the AI service. Please check your internet and try again.") from e
    except Exception as e:
        print("AI CLIENT ERROR:", repr(e))
        raise OpenAIClientError("The AI service returned an error. Please try again.") from e

    choices = getattr(response, "choices", None) or []
    first_msg = getattr(choices[0], "message", None) if choices else None
    text = (getattr(first_msg, "content", None) or "").strip()
    if not text:
        text = "I couldn't generate a response right now. Please try again."

    usage = getattr(response, "usage", None)
    tokens_used = None
    if usage is not None:
        total = getattr(usage, "total_tokens", None)
        if isinstance(total, int):
            tokens_used = total

    return {"text": text, "tokens_used": tokens_used}
