"""Library / RAG API schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LibraryDocumentSchema(BaseModel):
    id: str
    course_code: str
    title: str
    filename: str
    content_type: str
    chunk_count: int
    status: str
    uploaded_at: str


class LibrarySearchHitSchema(BaseModel):
    document_id: str
    document_title: str
    chunk_text: str
    score: float


class LibrarySearchResponseSchema(BaseModel):
    query: str
    hits: list[LibrarySearchHitSchema]


class LibrarySummarySchema(BaseModel):
    document_id: str
    title: str
    summary: str
    key_points: list[str] = Field(default_factory=list)


class FlashcardSchema(BaseModel):
    front: str
    back: str


class LibraryFlashcardsSchema(BaseModel):
    document_id: str
    title: str
    flashcards: list[FlashcardSchema]


class KnowledgeGraphNodeSchema(BaseModel):
    node_key: str
    title: str
    activity_type: str
    mastery: float = 0.5
    status: str = "available"
    prerequisites: list[str] = Field(default_factory=list)


class KnowledgeGraphEdgeSchema(BaseModel):
    source: str
    target: str


class KnowledgeGraphResponseSchema(BaseModel):
    course_code: str
    nodes: list[KnowledgeGraphNodeSchema]
    edges: list[KnowledgeGraphEdgeSchema]
