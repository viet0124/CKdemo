"""Unified LLM client abstraction (Mock for offline tests + OpenAI-compatible API/Ollama)."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    @abstractmethod
    def generate(self, prompt: str, temperature: float = 0.0, max_tokens: int = 256) -> str:
        """Generate completion text for the given prompt."""


class MockLLMClient(BaseLLMClient):
    """Deterministic offline mock client for smoke-testing notebooks & pipelines."""

    def __init__(self, model_name: str = "mock-llm", default_answer: str = "42") -> None:
        super().__init__(model_name=model_name)
        self.default_answer = default_answer

    def generate(self, prompt: str, temperature: float = 0.0, max_tokens: int = 256) -> str:
        lower = prompt.lower()
        if "is the coin still heads up?" in lower:
            return "The coin was flipped 2 times (even). So the answer is yes."
        if "take the last letters of the words" in lower:
            return 'The last letters concatenated are "ab". So the answer is ab.'
        if "answer choices:" in lower:
            return "Eliminating the other options leaves choice (a). So the answer is (a)."
        if "plausible?" in lower or "yes or no:" in lower:
            return "Based on background knowledge, this holds. So the answer is yes."
        return f"Step 1: decompose the problem. Step 2: compute result. The answer is {self.default_answer}."


class OpenAICompatibleClient(BaseLLMClient):
    """Client for OpenAI, Groq, OpenRouter, Gemini OpenAI-compat, or local Ollama/vLLM."""

    def __init__(
        self,
        model_name: str,
        base_url: str | None = None,
        api_key: str | None = None,
    ) -> None:
        super().__init__(model_name=model_name)
        try:
            from openai import OpenAI  # type: ignore
        except ImportError as exc:
            raise ImportError("Install `openai` package: pip install openai") from exc

        resolved_key = api_key or os.getenv("OPENAI_API_KEY") or "ollama"
        self._client = OpenAI(api_key=resolved_key, base_url=base_url)

    def generate(self, prompt: str, temperature: float = 0.0, max_tokens: int = 256) -> str:
        resp = self._client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": "Follow the exact Q/A format shown in the exemplars and end with 'The answer is <answer>.'",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return (resp.choices[0].message.content or "").strip()
