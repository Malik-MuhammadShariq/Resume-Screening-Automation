"""PDF text extraction.

Thin, well-documented wrapper around ``pypdf`` that turns an uploaded PDF
(resume) into plain text. All failure modes are normalised into a single
``PDFExtractionError`` so the API layer can map them to clean HTTP responses.
"""

from __future__ import annotations

import io

from pypdf import PdfReader

# PDF files begin with the 5-byte magic string "%PDF-". We allow leading
# whitespace/BOM so that slightly-off exports are still accepted.
_PDF_MAGIC = b"%PDF-"


class PDFExtractionError(ValueError):
    """Raised when a file cannot be read as a text-bearing PDF."""


def extract_text_from_bytes(file_bytes: bytes, *, filename: str = "resume.pdf") -> str:
    """Extract raw text from an in-memory PDF.

    Args:
        file_bytes: Raw bytes of the uploaded file.
        filename: Original filename, used only for error messages.

    Returns:
        The concatenated text of every page, stripped.

    Raises:
        PDFExtractionError: If the bytes are empty, are not a PDF, are
            encrypted, or contain no extractable text (e.g. a scan).
    """
    if not file_bytes:
        raise PDFExtractionError("The uploaded file is empty.")

    if not file_bytes.lstrip().startswith(_PDF_MAGIC):
        raise PDFExtractionError(
            f"'{filename}' does not look like a PDF. Please upload a .pdf resume."
        )

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception as exc:  # pypdf raises several parser-specific exception types
        raise PDFExtractionError(f"Could not read '{filename}': {exc}") from exc

    if reader.is_encrypted:
        # Many "encrypted" PDFs use an empty user password; try that first.
        try:
            reader.decrypt("")
        except Exception as exc:  # pragma: no cover - defensive
            raise PDFExtractionError(f"'{filename}' is password-protected.") from exc

    pages: list[str] = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            # A single malformed page should not sink the whole extraction.
            continue

    text = "\n".join(pages).strip()
    if not text:
        raise PDFExtractionError(
            f"No extractable text found in '{filename}'. It may be a scanned image "
            "PDF; OCR is outside the scope of this lightweight pipeline."
        )
    return text
