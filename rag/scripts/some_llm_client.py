"""Placeholder LLM client used by the dataset generators.

Replace the ``generate`` function with a call into your preferred
LLM provider (OpenAI, Azure OpenAI, GitHub Copilot agents, etc.).
"""

from __future__ import annotations


def generate(prompt: str) -> str:
    raise RuntimeError(
        "some_llm_client.generate is not configured. Wire this function to your LLM provider "
        "or monkeypatch it before running the generators."
    )
