"""Text extraction for library uploads."""

from __future__ import annotations

from io import BytesIO


def extract_text(content: bytes, filename: str, content_type: str) -> str:
    lower = filename.lower()

    if lower.endswith(".txt") or content_type.startswith("text/"):
        return content.decode("utf-8", errors="replace").strip()

    if lower.endswith(".pdf") or content_type == "application/pdf":
        return _extract_pdf(content)

    raise ValueError(f"Unsupported file type: {filename}")


def _extract_pdf(content: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(content))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n".join(pages).strip()
    if not text:
        raise ValueError("PDF contains no extractable text")
    return text
