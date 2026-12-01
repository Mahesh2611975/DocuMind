"""Schemas for document upload responses."""

from pydantic import BaseModel, Field

__all__ = ["DocumentUploadResponse", "ExtractedPageSummary"]


class ExtractedPageSummary(BaseModel):
    """Public page summary; extracted text is intentionally omitted."""

    page_number: int = Field(gt=0)
    character_count: int = Field(ge=0)


class DocumentUploadResponse(BaseModel):
    """Metadata returned after a successful PDF upload."""

    document_id: str = Field(min_length=1)
    original_filename: str = Field(min_length=1)
    total_pages: int = Field(gt=0)
    total_characters: int = Field(ge=0)
    pages: list[ExtractedPageSummary]
