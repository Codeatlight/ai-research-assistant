"""Utility helpers for text extraction and preprocessing."""

from __future__ import annotations

import re
from io import BytesIO
from typing import Iterable, List, Sequence

from PyPDF2 import PdfReader
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class UnsupportedFileTypeError(ValueError):
    """Raised when an unsupported file is uploaded."""


class EmptyDocumentError(ValueError):
    """Raised when the uploaded document does not contain extractable text."""


class DocumentParsingError(ValueError):
    """Raised when document binaries cannot be parsed."""


def extract_text(file_name: str, file_bytes: bytes) -> str:
    """Return plaintext extracted from a supported document type.

    Args:
        file_name: The uploaded filename, used to detect the extension.
        file_bytes: Raw file contents.

    Raises:
        UnsupportedFileTypeError: When the extension is not supported.
        EmptyDocumentError: When no readable text can be extracted.
    """

    lowered = file_name.lower()
    if lowered.endswith(".pdf"):
        text = _extract_pdf_text(file_bytes)
    elif lowered.endswith(".docx"):
        text = _extract_docx_text(file_bytes)
    elif lowered.endswith(".txt"):
        text = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise UnsupportedFileTypeError(
            f"Unsupported file type for '{file_name}'. "
            f"Allowed extensions: {', '.join(sorted(SUPPORTED_EXTENSIONS))}."
        )

    cleaned = clean_text(text)
    if not cleaned:
        raise EmptyDocumentError("The uploaded document does not contain readable text.")

    return cleaned


def _extract_pdf_text(file_bytes: bytes) -> str:
    buffer = BytesIO(file_bytes)
    reader = PdfReader(buffer)
    pages = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:  # pragma: no cover - PdfReader may error on malformed pages.
            continue
    return "\n".join(pages)


def _extract_docx_text(file_bytes: bytes) -> str:
    buffer = BytesIO(file_bytes)
    try:
        document = Document(buffer)
    except Exception as exc:  # pragma: no cover - depends on docx internals
        raise DocumentParsingError(
            "We could not read the DOCX file. Verify that it is not corrupted or in legacy .doc format."
        ) from exc
    return "\n".join(p.text for p in document.paragraphs)


def clean_text(text: str) -> str:
    """Normalize whitespace and strip out repeated blank lines."""

    text = text.replace("\r", " ").strip()
    text = re.sub(r"\s+", " ", text)
    return text


def split_into_sentences(text: str) -> List[str]:
    """Split text into rough sentences without requiring NLTK data files."""

    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [sent.strip() for sent in sentences if sent.strip()]


def chunk_sentences(sentences: Sequence[str], chunk_size: int = 40) -> Iterable[List[str]]:
    """Yield sentence chunks of roughly `chunk_size` sentences."""

    for idx in range(0, len(sentences), chunk_size):
        yield list(sentences[idx : idx + chunk_size])


