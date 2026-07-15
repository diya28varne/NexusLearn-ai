"""In-memory vector store for library RAG (dev + tests)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any


@dataclass
class VectorRecord:
    chunk_id: str
    text: str
    embedding: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)


class MemoryVectorStore:
    def __init__(self) -> None:
        self._collections: dict[str, list[VectorRecord]] = {}

    async def upsert_chunks(self, collection: str, records: list[VectorRecord]) -> None:
        bucket = self._collections.setdefault(collection, [])
        existing = {r.chunk_id: i for i, r in enumerate(bucket)}
        for record in records:
            if record.chunk_id in existing:
                bucket[existing[record.chunk_id]] = record
            else:
                bucket.append(record)

    async def search(
        self,
        collection: str,
        query_embedding: list[float],
        *,
        top_k: int = 5,
        filter_metadata: dict[str, Any] | None = None,
    ) -> list[tuple[VectorRecord, float]]:
        bucket = self._collections.get(collection, [])
        scored: list[tuple[VectorRecord, float]] = []

        for record in bucket:
            if filter_metadata:
                if any(record.metadata.get(k) != v for k, v in filter_metadata.items()):
                    continue
            score = _cosine_similarity(query_embedding, record.embedding)
            scored.append((record, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    async def delete_by_document(self, collection: str, document_id: str) -> None:
        bucket = self._collections.get(collection, [])
        self._collections[collection] = [
            r for r in bucket if r.metadata.get("document_id") != document_id
        ]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)
