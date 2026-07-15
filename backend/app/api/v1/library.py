"""AI Library endpoints — upload, search, summarize, knowledge graph."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile

from app.api.responses import success_response
from app.api.v1.library_deps import build_library_service
from app.application.services.library_service import LibraryService
from app.application.use_cases import NotFoundError, ValidationError
from app.core.dependencies import AuthenticatedUser, get_current_user

router = APIRouter(prefix="/library", tags=["AI Library"])


def get_library_service() -> LibraryService:
    return build_library_service()


@router.post("/upload")
async def upload_document(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[LibraryService, Depends(get_library_service)],
    file: UploadFile = File(...),
    course_code: Annotated[str, Query()] = "CS301",
):
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large (max 10MB)")

    try:
        doc = await service.upload_document(
            current_user.id,
            course_code,
            file.filename or "document.txt",
            file.content_type or "application/octet-stream",
            content,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, doc.model_dump())
    return body


@router.get("/documents")
async def list_documents(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[LibraryService, Depends(get_library_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        docs = await service.list_documents(course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, [d.model_dump() for d in docs])
    return body


@router.get("/search")
async def search_library(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[LibraryService, Depends(get_library_service)],
    q: Annotated[str, Query(min_length=1)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        results = await service.search(course_code, q)
    except (NotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    body, _ = success_response(request, results.model_dump())
    return body


@router.post("/{document_id}/summarize")
async def summarize_document(
    request: Request,
    document_id: str,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[LibraryService, Depends(get_library_service)],
):
    try:
        summary = await service.summarize(document_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, summary.model_dump())
    return body


@router.post("/{document_id}/flashcards")
async def generate_flashcards(
    request: Request,
    document_id: str,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[LibraryService, Depends(get_library_service)],
):
    try:
        cards = await service.generate_flashcards(document_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, cards.model_dump())
    return body


@router.get("/knowledge-graph")
async def knowledge_graph(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[LibraryService, Depends(get_library_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        graph = await service.get_knowledge_graph(current_user.id, course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, graph.model_dump())
    return body
