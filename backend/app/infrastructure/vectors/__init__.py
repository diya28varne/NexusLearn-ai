"""Vector store factory."""

from __future__ import annotations

from app.core.config import Settings
from app.infrastructure.vectors.chroma_vector_store import ChromaVectorStore
from app.infrastructure.vectors.memory_vector_store import MemoryVectorStore

_memory_singleton: MemoryVectorStore | None = None


def get_vector_store(settings: Settings):
    global _memory_singleton

    if settings.chroma_enabled:
        try:
            return ChromaVectorStore(settings.chroma_host, settings.chroma_port)
        except Exception:
            pass

    if _memory_singleton is None:
        _memory_singleton = MemoryVectorStore()
    return _memory_singleton
