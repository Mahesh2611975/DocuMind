"""Document upload routes for DocuMind."""

from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from ...core.config import settings
from ...rag.ingestion import PDFIngestionError, extract_document
from ...schemas.documents import DocumentUploadResponse, ExtractedPageSummary

router = APIRouter(prefix="/documents", tags=["documents"])

__all__ = ["router"]


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(file: UploadFile = File(...)) -> DocumentUploadResponse:
    """Validate, extract, and safely store an uploaded PDF."""
    content = await file.read(settings.max_upload_size_bytes + 1)

    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=413,
            detail="PDF exceeds the 20 MB limit.",
        )
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    try:
        extracted = extract_document(content)
    except PDFIngestionError as exc:
        # The user-supplied filename is metadata only; it never becomes a path.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    document_id = uuid4().hex
    stored_path = settings.upload_dir / f"{document_id}.pdf"

    try:
        settings.upload_dir.mkdir(parents=True, exist_ok=True)
        stored_path.write_bytes(content)
    except OSError as exc:
        # Avoid leaving a partially written file if storage fails.
        stored_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Uploaded PDF could not be stored.",
        ) from exc

    return DocumentUploadResponse(
        document_id=document_id,
        original_filename=file.filename or "unknown.pdf",
        total_pages=extracted.total_pages,
        total_characters=extracted.total_characters,
        pages=[
            ExtractedPageSummary(
                page_number=page.page_number,
                character_count=page.character_count,
            )
            for page in extracted.pages
        ],
    )
