"""Ollama local LLM provider (Llama 3 and others)."""

from __future__ import annotations

import httpx

from app.core.config import Settings
from app.infrastructure.ai.providers.base import LLMProvider, LLMResponse


class OllamaProvider(LLMProvider):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def model_name(self) -> str:
        return self._settings.llm_model

    async def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        payload = {
            "model": self._settings.llm_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        }

        async with httpx.AsyncClient(timeout=self._settings.llm_timeout_seconds) as client:
            response = await client.post(
                f"{self._settings.ollama_base_url.rstrip('/')}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        content = data.get("message", {}).get("content", "")
        return LLMResponse(content=content, prompt_tokens=0, completion_tokens=0)
