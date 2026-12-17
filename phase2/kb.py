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
    Rule(
        name="R6",
        head=("pin_for_credit_trap", "?m"),
        body=[("unsolicited_collect_request", "?m")],
    ),
    Rule(
        name="R7",
        head=("pin_for_credit_trap", "?m"),
        body=[("asks_qr_to_receive_money", "?m")],
    ),
    Rule(
        name="R8",
        head=("impersonation_scam", "?m"),
        body=[("claims_bank_or_authority", "?m"), ("threatens_account_block", "?m")],
    ),
    Rule(
        name="R9",
        head=("phishing_or_remote_access_risk", "?m"),
        body=[("has_unknown_or_short_link", "?m"), ("impersonation_scam", "?m")],
    ),
    Rule(
        name="R10",
        head=("phishing_or_remote_access_risk", "?m"),
        body=[("asks_remote_access_or_apk", "?m")],
    ),
    Rule(
        name="R11",
        head=("fake_offer_scam", "?m"),
        body=[("promises_easy_prize_or_loan", "?m"), ("asks_upfront_payment_or_fee", "?m")],
    ),
    Rule(
        name="R12",
        head=("unverified_claim", "?m"),
        body=[("is_viral_forward", "?m"), ("lacks_official_source", "?m")],
    ),
    Rule(
        name="R13",
        head=("misinformation_risk", "?m"),
        body=[("unverified_claim", "?m"), ("claims_upi_rule_or_fee_change", "?m")],
    ),
    Rule(
        name="R14",
        head=("do_not_pay_or_share_details", "?m"),
        body=[("fake_offer_scam", "?m")],
    ),
    Rule(
        name="R15",
        head=("verify_via_official_source", "?m"),
        body=[("misinformation_risk", "?m")],
    ),
    Rule(
        name="R16",
        head=("preserve_evidence_and_freeze", "?m"),
        body=[("urgent_1930_and_bank_action", "?m")],
    ),
]
