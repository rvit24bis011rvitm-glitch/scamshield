"""PII masking utilities.

Masks personal/sensitive data before sending to OpenAI or logging.
Preserves helpline 1930 and suspicious links so the bot can still use them.
"""
from __future__ import annotations

import re

# Placeholders used to protect values we must keep intact.
_URL_PLACEHOLDER = "__URL_{i}__"
_HELPLINE_1930_PLACEHOLDER = "__HELPLINE_1930__"


def _protect_urls(text: str) -> tuple[str, list[str]]:
    """Replace URLs with placeholders so they are not mangled by masking."""
    urls: list[str] = []

    def repl(match: re.Match[str]) -> str:
        urls.append(match.group(0))
        return _URL_PLACEHOLDER.format(i=len(urls) - 1)

    # Match http(s) URLs and bare www. links.
    url_pattern = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>'\"]+")
    return url_pattern.sub(repl, text), urls


def _restore_urls(text: str, urls: list[str]) -> str:
    for i, url in enumerate(urls):
        text = text.replace(_URL_PLACEHOLDER.format(i=i), url)
    return text


def _protect_1930(text: str) -> str:
    """Protect the national cyber helpline number 1930 from masking."""
    # Match 1930 as a standalone token (not part of a longer number).
    return re.sub(r"(?<!\d)1930(?!\d)", _HELPLINE_1930_PLACEHOLDER, text)


def _restore_1930(text: str) -> str:
    return text.replace(_HELPLINE_1930_PLACEHOLDER, "1930")


def mask_text(text: str) -> str:
    """Return text with common PII/secrets masked.

    Masked: phone numbers, UPI IDs, account/card numbers, OTPs, emails, USNs.
    Preserved: helpline 1930 and URLs/suspicious links.
    """
    if not text:
        return text

    masked, urls = _protect_urls(text)
    masked = _protect_1930(masked)

    # Email addresses (mask before generic UPI ID rule).
    masked = re.sub(
        r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b",
        "[EMAIL_REDACTED]",
        masked,
    )

    # UPI IDs (e.g. name@bank, 9876543210@ybl). Kept after email rule.
    masked = re.sub(
        r"\b[A-Za-z0-9.\-_]{2,}@[A-Za-z]{2,}[A-Za-z0-9.\-]*\b",
        "[UPI_ID_REDACTED]",
        masked,
    )

    # OTPs: explicit OTP/one-time-password mentions followed by digits.
    masked = re.sub(
        r"(?i)\b(otp|one[- ]?time[- ]?password|pin code)\b\s*[:=\-is]*\s*\b\d{4,8}\b",
        r"\1 [OTP_REDACTED]",
        masked,
    )
    # Also mask "123456 is your OTP" style.
    masked = re.sub(
        r"(?i)\b\d{4,8}\b\s*(?=(?:is\s+)?(?:your\s+)?(?:otp|one[- ]?time[- ]?password))",
        "[OTP_REDACTED] ",
        masked,
    )

    # Indian phone numbers (+91/0 optional, 10 digits starting 6-9), with separators.
    # Run before card/account rules so phone numbers aren't mis-masked.
    masked = re.sub(
        r"(?<!\d)(?:\+91[\s\-]?|91[\s\-]?|0)?[6-9]\d[\d\s\-]{8,12}\d(?!\d)",
        lambda m: "[PHONE_REDACTED]" if 10 <= _digit_count(m.group(0)) <= 13 else m.group(0),
        masked,
    )
    # Plain 10-digit mobile numbers (no separators).
    masked = re.sub(
        r"(?<!\d)[6-9]\d{9}(?!\d)",
        "[PHONE_REDACTED]",
        masked,
    )

    # Card numbers: 12-19 digits formatted with spaces/dashes (common card formatting).
    masked = re.sub(
        r"(?<!\d)\d(?:[ \-]?\d){11,18}(?!\d)",
        lambda m: "[CARD_REDACTED]" if 12 <= _digit_count(m.group(0)) <= 19 and (" " in m.group(0) or "-" in m.group(0)) else m.group(0),
        masked,
    )

    # Bank/account-like long digit sequences (9-18 contiguous digits) not already masked.
    # Also catches contiguous card-like numbers as sensitive (safer to over-mask than leak).
    masked = re.sub(
        r"(?<!\d)\d{9,18}(?!\d)",
        "[ACCOUNT_REDACTED]",
        masked,
    )

    # USN (common VTU format like 1AB21CS001). Conservative pattern.
    masked = re.sub(
        r"\b[1-9][A-Za-z]{2}\d{2}[A-Za-z]{2,3}\d{3}\b",
        "[USN_REDACTED]",
        masked,
    )

    masked = _restore_1930(masked)
    masked = _restore_urls(masked, urls)
    return masked


def _digit_count(value: str) -> int:
    return sum(ch.isdigit() for ch in value)
