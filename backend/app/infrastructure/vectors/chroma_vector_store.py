"""Optional ChromaDB vector store adapter."""

from __future__ import annotations

from typing import Any

from app.infrastructure.vectors.memory_vector_store import VectorRecord


class ChromaVectorStore:
    def __init__(self, host: str, port: int) -> None:
        import chromadb

        self._client = chromadb.HttpClient(host=host, port=port)

    def _collection(self, name: str):
        return self._client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})

    async def upsert_chunks(self, collection: str, records: list[VectorRecord]) -> None:
        if not records:
            return
        coll = self._collection(collection)
        coll.upsert(
            ids=[r.chunk_id for r in records],
            embeddings=[r.embedding for r in records],
            documents=[r.text for r in records],
            metadatas=[r.metadata for r in records],
        )

    async def search(
        self,
        collection: str,
        query_embedding: list[float],
        *,
        top_k: int = 5,
        filter_metadata: dict[str, Any] | None = None,
    ) -> list[tuple[VectorRecord, float]]:
        coll = self._collection(collection)
        where = filter_metadata if filter_metadata else None
        result = coll.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
        )
        hits: list[tuple[VectorRecord, float]] = []
        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        for chunk_id, text, meta, dist in zip(ids, docs, metas, distances, strict=False):
            score = 1.0 - float(dist) if dist is not None else 0.0
            hits.append(
                (
                    VectorRecord(
                        chunk_id=chunk_id,
                        text=text or "",
                        embedding=[],
                        metadata=meta or {},
                    ),
                    score,
                )
            )
        return hits

    async def delete_by_document(self, collection: str, document_id: str) -> None:
        coll = self._collection(collection)
        coll.delete(where={"document_id": document_id})
