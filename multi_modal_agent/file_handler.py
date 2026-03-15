"""File handling utilities — read PDFs, CSVs, JSON, and Markdown."""

from __future__ import annotations

import csv
import io
import json
import mimetypes
from pathlib import Path
from typing import Any


class FileHandler:
    """Detect file types and extract content from common document formats.

    Supported formats:
        - PDF (requires ``PyPDF2``)
        - CSV
        - JSON
        - Markdown / plain text
    """

    MIME_MAP: dict[str, str] = {
        ".pdf": "application/pdf",
        ".csv": "text/csv",
        ".json": "application/json",
        ".md": "text/markdown",
        ".txt": "text/plain",
    }

    @staticmethod
    def detect_type(path: str | Path) -> str:
        """Return the MIME type for the file at *path*.

        Uses the extension first; falls back to ``mimetypes.guess_type``.
        """
        path = Path(path)
        ext = path.suffix.lower()
        if ext in FileHandler.MIME_MAP:
            return FileHandler.MIME_MAP[ext]
        guessed, _ = mimetypes.guess_type(str(path))
        return guessed or "application/octet-stream"

    @staticmethod
    def read_pdf_text(path: str | Path) -> str:
        """Extract text from every page of a PDF file.

        Requires the ``PyPDF2`` package.  Returns concatenated page text
        separated by newlines.

        Raises:
            ImportError: If ``PyPDF2`` is not installed.
            FileNotFoundError: If *path* does not exist.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {path}")
        try:
            from PyPDF2 import PdfReader  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "PyPDF2 is required for PDF reading. Install it with: pip install PyPDF2"
            ) from exc
        reader = PdfReader(str(path))
        pages: list[str] = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n".join(pages)

    @staticmethod
    def read_csv(path: str | Path) -> list[dict[str, str]]:
        """Read a CSV file and return rows as a list of dicts.

        The first row is used as the header.

        Raises:
            FileNotFoundError: If *path* does not exist.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"CSV not found: {path}")
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            return list(reader)

    @staticmethod
    def read_json(path: str | Path) -> Any:
        """Parse a JSON file and return the decoded Python object.

        Raises:
            FileNotFoundError: If *path* does not exist.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"JSON file not found: {path}")
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)

    @staticmethod
    def read_markdown(path: str | Path) -> str:
        """Read a Markdown (or plain-text) file and return its contents.

        Raises:
            FileNotFoundError: If *path* does not exist.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        return path.read_text(encoding="utf-8")
