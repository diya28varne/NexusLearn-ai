"""AI Library: ingest, search, summarize, flashcards."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bson import ObjectId

from app.application.services.adaptive_service import AdaptiveService
from app.application.use_cases import NotFoundError, ValidationError
from app.core.config import Settings
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_library_repository import MongoLibraryRepository
from app.infrastructure.library.chunker import chunk_text
from app.infrastructure.library.embedder import Embedder
from app.infrastructure.library.text_extractor import extract_text
from app.infrastructure.vectors.memory_vector_store import VectorRecord
from app.schemas.library import (
    FlashcardSchema,
    KnowledgeGraphEdgeSchema,
    KnowledgeGraphNodeSchema,
    KnowledgeGraphResponseSchema,
    LibraryDocumentSchema,
    LibraryFlashcardsSchema,
    LibrarySearchHitSchema,
    LibrarySearchResponseSchema,
    LibrarySummarySchema,
)


class LibraryService:
    def __init__(
        self,
        settings: Settings,
        library_repo: MongoLibraryRepository,
        course_repo: MongoCourseRepository,
        vector_store,
        orchestrator: AIOrchestrator,
        adaptive_service: AdaptiveService | None = None,
    ) -> None:
        self._settings = settings
        self._library = library_repo
        self._courses = course_repo
        self._vectors = vector_store
        self._orchestrator = orchestrator
        self._adaptive = adaptive_service
        self._embedder = Embedder(settings)
        self._upload_dir = Path(settings.library_upload_dir)
        self._upload_dir.mkdir(parents=True, exist_ok=True)

    async def _resolve_course(self, course_code: str):
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")
        return course

    @staticmethod
    def _collection_name(course_code: str) -> str:
        return f"library_{course_code.lower()}"

    async def upload_document(
        self,
        user_id: str,
        course_code: str,
        filename: str,
        content_type: str,
        content: bytes,
    ) -> LibraryDocumentSchema:
        course = await self._resolve_course(course_code)

        try:
            text = extract_text(content, filename, content_type)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        title = Path(filename).stem.replace("_", " ").title()
        now = datetime.now(UTC)
        doc_id = ObjectId()

        file_path = self._upload_dir / f"{str(doc_id).replace('/', '_')}_{filename}"
        file_path.write_bytes(content)

        await self._library.insert_document(
            {
                "_id": doc_id,
                "user_id": ObjectId(user_id),
                "course_id": ObjectId(course.id),
                "course_code": course.code,
                "title": title,
                "filename": filename,
                "content_type": content_type,
                "file_path": str(file_path),
                "text_preview": text[:500],
                "full_text": text,
                "chunk_count": 0,
                "status": "processing",
                "uploaded_at": now,
                "updated_at": now,
            }
        )

        chunks = chunk_text(text)
        embeddings = await self._embedder.embed(chunks)
        collection = self._collection_name(course.code)

        records = [
            VectorRecord(
                chunk_id=f"{doc_id}_{i}",
                text=chunk,
                embedding=embedding,
                metadata={
                    "document_id": str(doc_id),
                    "document_title": title,
                    "course_code": course.code,
                    "chunk_index": i,
                },
            )
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=False))
        ]
        await self._vectors.upsert_chunks(collection, records)
        await self._library.update_status(doc_id, status="ready", chunk_count=len(chunks))

        return LibraryDocumentSchema(
            id=str(doc_id),
            course_code=course.code,
            title=title,
            filename=filename,
            content_type=content_type,
            chunk_count=len(chunks),
            status="ready",
            uploaded_at=now.isoformat(),
        )

    async def list_documents(self, course_code: str) -> list[LibraryDocumentSchema]:
        course = await self._resolve_course(course_code)
        docs = await self._library.list_for_course(ObjectId(course.id))
        return [
            LibraryDocumentSchema(
                id=str(doc["_id"]),
                course_code=course.code,
                title=doc.get("title", ""),
                filename=doc.get("filename", ""),
                content_type=doc.get("content_type", ""),
                chunk_count=int(doc.get("chunk_count", 0)),
                status=doc.get("status", "ready"),
                uploaded_at=doc.get("uploaded_at", datetime.now(UTC)).isoformat(),
            )
            for doc in docs
        ]

    async def search(self, course_code: str, query: str, top_k: int = 5) -> LibrarySearchResponseSchema:
        course = await self._resolve_course(course_code)
        if not query.strip():
            raise ValidationError("Query cannot be empty")

        embedding = (await self._embedder.embed([query]))[0]
        collection = self._collection_name(course.code)
        hits = await self._vectors.search(collection, embedding, top_k=top_k)

        return LibrarySearchResponseSchema(
            query=query,
            hits=[
                LibrarySearchHitSchema(
                    document_id=record.metadata.get("document_id", ""),
                    document_title=record.metadata.get("document_title", ""),
                    chunk_text=record.text,
                    score=round(score, 4),
                )
                for record, score in hits
            ],
        )

    async def retrieve_for_rag(self, course_code: str, query: str, top_k: int = 3) -> list[str]:
        try:
            result = await self.search(course_code, query, top_k=top_k)
        except (NotFoundError, ValidationError):
            return []
        return [hit.chunk_text for hit in result.hits]

    async def summarize(self, document_id: str) -> LibrarySummarySchema:
        doc = await self._get_doc(document_id)
        if doc.get("summary"):
            return LibrarySummarySchema(
                document_id=document_id,
                title=doc.get("title", ""),
                summary=doc["summary"],
                key_points=list(doc.get("key_points", [])),
            )

        text = doc.get("full_text") or doc.get("text_preview", "")
        result = await self._orchestrator.summarize_document(text, doc.get("title", ""))
        await self._library.save_generated(
            ObjectId(document_id),
            summary=result["summary"],
            key_points=result.get("key_points", []),
        )
        return LibrarySummarySchema(
            document_id=document_id,
            title=doc.get("title", ""),
            summary=result["summary"],
            key_points=result.get("key_points", []),
        )

    async def generate_flashcards(self, document_id: str) -> LibraryFlashcardsSchema:
        doc = await self._get_doc(document_id)
        if doc.get("flashcards"):
            cards = [FlashcardSchema(front=c["front"], back=c["back"]) for c in doc["flashcards"]]
            return LibraryFlashcardsSchema(
                document_id=document_id,
                title=doc.get("title", ""),
                flashcards=cards,
            )

        text = doc.get("full_text") or doc.get("text_preview", "")
        result = await self._orchestrator.generate_flashcards(text, doc.get("title", ""))
        raw_cards = result.get("flashcards", [])
        await self._library.save_generated(ObjectId(document_id), flashcards=raw_cards)
        cards = [FlashcardSchema(front=c["front"], back=c["back"]) for c in raw_cards]
        return LibraryFlashcardsSchema(
            document_id=document_id,
            title=doc.get("title", ""),
            flashcards=cards,
        )

    async def get_knowledge_graph(self, user_id: str, course_code: str) -> KnowledgeGraphResponseSchema:
        if not self._adaptive:
            raise NotFoundError("Knowledge graph requires adaptive service")

        path = await self._adaptive.get_path(user_id, course_code)
        nodes = [
            KnowledgeGraphNodeSchema(
                node_key=n.node_key,
                title=n.title,
                activity_type=n.activity_type,
                mastery=n.mastery,
                status=n.status,
                prerequisites=n.prerequisites,
            )
            for n in path.nodes
        ]
        edges = [
            KnowledgeGraphEdgeSchema(source=prereq, target=node.node_key)
            for node in path.nodes
            for prereq in node.prerequisites
        ]
        return KnowledgeGraphResponseSchema(
            course_code=path.course_code,
            nodes=nodes,
            edges=edges,
        )

    async def _get_doc(self, document_id: str) -> dict[str, Any]:
        doc = await self._library.get_by_id(document_id)
        if not doc:
            raise NotFoundError("Document not found")
        return doc
