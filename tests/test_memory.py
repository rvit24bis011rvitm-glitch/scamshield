"""Tests for session memory trimming."""
from backend.memory import trim_messages


def test_trim_messages_keeps_last_n_turns():
    messages = []
    for i in range(5):
        messages.append({"role": "user", "content": f"u{i}"})
        messages.append({"role": "assistant", "content": f"a{i}"})

    trimmed = trim_messages(messages, max_turns=2)
    assert trimmed == [
        {"role": "user", "content": "u3"},
        {"role": "assistant", "content": "a3"},
        {"role": "user", "content": "u4"},
        {"role": "assistant", "content": "a4"},
    ]


def test_trim_messages_zero():
    assert trim_messages([{"role": "user", "content": "hi"}], max_turns=0) == []
