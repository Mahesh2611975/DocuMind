"""Tests for PDF ingestion and document upload."""

from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.api.v1 import documents as documents_module
from app.core.config import settings
from app.main import app
from app.rag.ingestion import (
    EncryptedPDFError,
    EmptyPDFError,
    ExtractedDocument,
    InvalidPDFError,
    TextFreePDFError,
    clean_text,
    extract_document,
)


def make_pdf(
    texts: list[str],
    *,
    text_free: bool = False,
    encrypted: bool = False,
) -> bytes:
    """Create a PDF in memory with one page per text value."""
    document = pymupdf.open()
    for text in texts:
        page = document.new_page()
        if text_free:
            page.draw_line((72, 72), (300, 72))
        else:
            page.insert_text((72, 72), text, fontsize=12)

    if encrypted:
        payload = document.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw="secret",
            owner_pw="owner",
        )
    else:
        payload = document.tobytes()
    document.close()
    return payload


@pytest.fixture()
def upload_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redirect uploads to a temporary directory for every test."""
    target = tmp_path / "uploads"
    monkeypatch.setattr(
        documents_module,
        "settings",
        replace(documents_module.settings, upload_dir=target),
    )
    return target


@pytest.fixture()
def client(upload_dir: Path) -> Iterator[TestClient]:
    """Create one in-process test client per test."""
    with TestClient(app) as test_client:
        yield test_client


def post_pdf(
    client: TestClient,
    filename: str,
    content: bytes,
    content_type: str = "application/pdf",
):
    """Post a file to the upload endpoint."""
    return client.post(
        "/api/v1/documents/upload",
        files={"file": (filename, content, content_type)},
    )


def test_clean_text_collapses_whitespace_but_keeps_line_breaks() -> None:
    result = clean_text("  Hello   DocuMind \n\n  Works \r\n")

    assert result == "Hello DocuMind\nWorks"


def test_extracts_text_from_single_page_pdf() -> None:
    result = extract_document(make_pdf(["Hello DocuMind"]))

    assert isinstance(result, ExtractedDocument)
    assert result.total_pages == 1
    assert result.pages[0].page_number == 1
    assert "Hello DocuMind" in result.pages[0].text
    assert result.pages[0].character_count == len(result.pages[0].text)
    assert result.total_characters == result.pages[0].character_count


def test_extracts_multiple_pages_and_preserves_page_numbers() -> None:
    result = extract_document(make_pdf(["First page", "Second page", "Third page"]))

    assert [page.page_number for page in result.pages] == [1, 2, 3]
    assert result.total_pages == 3
    assert all("page" in page.text.lower() for page in result.pages)
    assert result.total_characters == sum(
        page.character_count for page in result.pages
    )


def test_rejects_empty_pdf_bytes() -> None:
    with pytest.raises(EmptyPDFError):
        extract_document(b"")


def test_rejects_invalid_pdf_bytes() -> None:
    with pytest.raises(InvalidPDFError):
        extract_document(b"%PDF-not-really-a-document")


def test_rejects_encrypted_pdf() -> None:
    with pytest.raises(EncryptedPDFError):
        extract_document(make_pdf(["Secret report"], encrypted=True))


def test_rejects_text_free_pdf() -> None:
    with pytest.raises(TextFreePDFError):
        extract_document(make_pdf([""], text_free=True))


@pytest.mark.parametrize(
    ("filename", "content", "content_type"),
    [
        ("empty.pdf", b"", "application/pdf"),
        ("broken.pdf", b"%PDF-not-really-a-document", "application/pdf"),
        ("notes.txt", b"plain text notes", "text/plain"),
        ("scan.pdf", make_pdf([""], text_free=True), "application/pdf"),
        ("secret.pdf", make_pdf(["Secret"], encrypted=True), "application/pdf"),
    ],
)
def test_upload_rejects_invalid_files_without_saving(
    client: TestClient,
    upload_dir: Path,
    filename: str,
    content: bytes,
    content_type: str,
) -> None:
    response = post_pdf(client, filename, content, content_type)

    assert response.status_code == 400
    assert list(upload_dir.glob("*.pdf")) == []


def test_upload_rejects_oversized_pdf(client: TestClient, upload_dir: Path) -> None:
    oversized = b"%PDF-" + b"0" * settings.max_upload_size_bytes

    response = post_pdf(client, "large.pdf", oversized)

    assert response.status_code == 413
    assert list(upload_dir.glob("*.pdf")) == []


def test_upload_returns_metadata_without_extracted_text(
    client: TestClient,
    upload_dir: Path,
) -> None:
    pdf = make_pdf(["Quarterly report", "Second quarter"])

    response = post_pdf(client, "quarterly report.pdf", pdf)

    assert response.status_code == 201
    body = response.json()
    assert body["original_filename"] == "quarterly report.pdf"
    assert len(body["document_id"]) == 32
    assert body["total_pages"] == 2
    assert [page["page_number"] for page in body["pages"]] == [1, 2]
    assert body["total_characters"] == sum(
        page["character_count"] for page in body["pages"]
    )
    assert "text" not in body
    assert "Quarterly report" not in str(body)

    stored_files = list(upload_dir.glob("*.pdf"))
    assert [path.name for path in stored_files] == [f"{body['document_id']}.pdf"]
    assert stored_files[0].read_bytes() == pdf
