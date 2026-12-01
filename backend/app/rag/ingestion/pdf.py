"""PDF text extraction using PyMuPDF.

This module works with in-memory PDF bytes. It does not persist files, store
metadata, or perform any later RAG stage such as chunking or embedding.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

import pymupdf

PDF_SIGNATURE = b"%PDF-"

__all__ = [
    "EncryptedPDFError",
    "EmptyPDFError",
    "ExtractedDocument",
    "ExtractedPage",
    "InvalidPDFError",
    "PDFIngestionError",
    "TextFreePDFError",
    "clean_text",
    "extract_document",
    "extract_page",
    "open_pdf",
]


class PDFIngestionError(ValueError):
    """Base error for PDF validation and extraction failures."""


class EmptyPDFError(PDFIngestionError):
    """Raised when the upload has no bytes or the PDF has no pages."""


class InvalidPDFError(PDFIngestionError):
    """Raised when the bytes are not a readable PDF."""


class EncryptedPDFError(PDFIngestionError):
    """Raised when the PDF is password-protected."""


class TextFreePDFError(PDFIngestionError):
    """Raised when no page contains extractable text."""


@dataclass(frozen=True)
class ExtractedPage:
    """Text and metadata for a single PDF page."""

    page_number: int
    text: str
    character_count: int


@dataclass(frozen=True)
class ExtractedDocument:
    """Structured extraction result for an entire PDF."""

    pages: tuple[ExtractedPage, ...]

    @property
    def total_pages(self) -> int:
        """Return the number of extracted pages."""
        return len(self.pages)

    @property
    def total_characters(self) -> int:
        """Return the cleaned character count across all pages."""
        return sum(page.character_count for page in self.pages)


def clean_text(text: str) -> str:
    """Normalize whitespace without merging separate text lines."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").replace("\xa0", " ")
    lines = [" ".join(line.split()) for line in normalized.split("\n")]
    return "\n".join(line for line in lines if line)


@contextmanager
def open_pdf(content: bytes) -> Iterator[pymupdf.Document]:
    """Validate bytes and yield an open PyMuPDF document."""
    if not content:
        raise EmptyPDFError("Uploaded file is empty.")
    if not content.startswith(PDF_SIGNATURE):
        raise InvalidPDFError("Uploaded file is not a valid PDF.")

    try:
        document = pymupdf.open(stream=content, filetype="pdf")
    except Exception as exc:
        raise InvalidPDFError("PDF file could not be opened.") from exc

    try:
        if document.is_encrypted:
            raise EncryptedPDFError("Encrypted PDFs are not supported.")
        if document.page_count == 0:
            raise EmptyPDFError("PDF contains no pages.")
        yield document
    finally:
        document.close()


def extract_page(page: pymupdf.Page, page_number: int) -> ExtractedPage:
    """Extract and clean text from one page."""
    text = clean_text(page.get_text("text"))
    return ExtractedPage(
        page_number=page_number,
        text=text,
        character_count=len(text),
    )


def extract_document(content: bytes) -> ExtractedDocument:
    """Extract structured text from every page of a PDF byte payload."""
    with open_pdf(content) as document:
        pages = tuple(
            extract_page(document.load_page(index), page_number=index + 1)
            for index in range(document.page_count)
        )

    if not any(page.text for page in pages):
        raise TextFreePDFError("PDF contains no extractable text.")

    return ExtractedDocument(pages=pages)
