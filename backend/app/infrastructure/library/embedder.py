"""Text embedding for RAG retrieval."""

from __future__ import annotations

import hashlib
import math

import httpx

from app.core.config import Settings

EMBED_DIM = 64


class Embedder:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        if self._settings.dev_ai_mock or not self._settings.llm_api_key:
            return [_mock_embedding(t) for t in texts]

        if self._settings.llm_provider == "openai":
            return await self._openai_embed(texts)

        return [_mock_embedding(t) for t in texts]

    async def _openai_embed(self, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.openai.com/v1/embeddings",
                headers={"Authorization": f"Bearer {self._settings.llm_api_key}"},
                json={"model": "text-embedding-3-small", "input": texts},
            )
            response.raise_for_status()
            data = response.json()["data"]
            return [item["embedding"] for item in sorted(data, key=lambda x: x["index"])]


def _mock_embedding(text: str) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = [((digest[i % len(digest)] / 255.0) * 2 - 1) for i in range(EMBED_DIM)]
    norm = math.sqrt(sum(v * v for v in values)) or 1.0
    return [v / norm for v in values]
