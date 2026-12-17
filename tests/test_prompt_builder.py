"""Tests for prompt builder loading runtime files."""
from pathlib import Path

from backend import prompt_builder


def test_build_system_instructions_includes_knowledge(tmp_path, monkeypatch):
    prompt = tmp_path / "system_prompt.txt"
    knowledge = tmp_path / "knowledge.md"
    prompt.write_text("SYSTEM PROMPT TEST", encoding="utf-8")
    knowledge.write_text("KNOWLEDGE TEST CONTENT", encoding="utf-8")

    monkeypatch.setattr(prompt_builder, "PROMPT_PATH", prompt)
    monkeypatch.setattr(prompt_builder, "KNOWLEDGE_PATH", knowledge)

    built = prompt_builder.build_system_instructions()
    assert "SYSTEM PROMPT TEST" in built
    assert "KNOWLEDGE TEST CONTENT" in built
    assert "KNOWLEDGE BASE" in built
