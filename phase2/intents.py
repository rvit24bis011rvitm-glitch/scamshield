"""Intent recognition for ScamShield Phase 2: regex only, works offline."""
import re

# Checked from top to bottom: the first match wins.
PATTERNS = [
    ("money_lost", r"\bi (have )?(sent|paid|lost|transferred)\b|money (was |got )?(lost|gone|debited|deducted)"),
    ("why", r"^\s*why\b"),
    ("report_scam", r"\b(report|complain|complaint|helpline|1930)\b"),
    ("explain_scam", r"\b(what is|what's|explain|how does)\b.*\b(scam|fraud|phishing)\b"),
    ("check_message", r"\b(upi pin|otp|kyc|cashback|lottery|prize|won|click|link|blocked|suspended)\b|https?://"),
    ("greeting", r"^\s*(hi|hello|hey|namaste)\b[\s!.]*$"),
    ("out_of_scope", r"\b(assignment|homework|movie|cricket|weather|election|recipe)\b"),
]


def detect_intent(text: str) -> str:
    text = text.lower()
    for intent, pattern in PATTERNS:
        if re.search(pattern, text):
            return intent
    return "unknown"


if __name__ == "__main__":
    while True:
        message = input("You (blank to quit): ").strip()
        if not message:
            break
        print("Intent:", detect_intent(message))