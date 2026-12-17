"""Tests for PII masking."""
from backend.masking import mask_text


def test_masks_phone_and_upi_and_email():
    text = "Call me at +91 9876543210 or pay ravi.kumar@ybl, email me at ravi@example.com"
    masked = mask_text(text)
    assert "+91 9876543210" not in masked
    assert "ravi.kumar@ybl" not in masked
    assert "ravi@example.com" not in masked
    assert "[PHONE_REDACTED]" in masked
    assert "[UPI_ID_REDACTED]" in masked
    assert "[EMAIL_REDACTED]" in masked


def test_preserves_helpline_1930_and_links():
    text = "Call 1930 now and report at https://cybercrime.gov.in or visit www.npci.org.in"
    masked = mask_text(text)
    assert "1930" in masked
    assert "https://cybercrime.gov.in" in masked
    assert "www.npci.org.in" in masked


def test_masks_otp_and_account_and_card():
    text = "OTP is 123456. Account 1234567890123 card 4111 1111 1111 1111"
    masked = mask_text(text)
    assert "123456" not in masked
    assert "1234567890123" not in masked
    assert "4111 1111 1111 1111" not in masked
    assert "[OTP_REDACTED]" in masked
    assert "[ACCOUNT_REDACTED]" in masked
    assert "[CARD_REDACTED]" in masked


def test_masks_usn():
    text = "My USN is 1AB21CS001 please help"
    masked = mask_text(text)
    assert "1AB21CS001" not in masked
    assert "[USN_REDACTED]" in masked
