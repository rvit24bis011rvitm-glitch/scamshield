"""Knowledge base for ScamShield India (Phase 2)."""

from dataclasses import dataclass
from typing import Any

Atom = tuple[Any, ...]


@dataclass(frozen=True)
class Rule:
    name: str
    head: Atom
    body: list[Atom]


# Sample facts for testing (update or expand as needed)
INITIAL_FACTS: set[Atom] = {
    ("asks_pin_or_qr_to_receive", "msg1"),
    ("creates_urgency_or_reward", "msg1"),
    ("has_link_or_app_or_screen_ask", "msg1"),
}

# Core IF-THEN rules (expand this list to 15+ rules for Step 3)
RULES: list[Rule] = [
    Rule(
        name="R1",
        head=("pin_for_credit_trap", "?m"),
        body=[("asks_pin_or_qr_to_receive", "?m")],
    ),
    Rule(
        name="R2",
        head=("high_risk_upi_scam", "?m"),
        body=[("pin_for_credit_trap", "?m"), ("creates_urgency_or_reward", "?m")],
    ),
    Rule(
        name="R3",
        head=("phishing_or_remote_access_risk", "?m"),
        body=[("has_link_or_app_or_screen_ask", "?m")],
    ),
    Rule(
        name="R4",
        head=("critical_scam_do_not_pay_or_click", "?m"),
        body=[("high_risk_upi_scam", "?m"), ("phishing_or_remote_access_risk", "?m")],
    ),
    Rule(
        name="R5",
        head=("urgent_1930_and_bank_action", "?m"),
        body=[("money_lost_or_secret_shared", "?m")],
    ),
]
