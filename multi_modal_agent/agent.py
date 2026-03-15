"""Core multi-modal agent that orchestrates text, image, audio, and file processing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from multi_modal_agent.audio import AudioHandler
from multi_modal_agent.file_handler import FileHandler
from multi_modal_agent.image import ImageProcessor
from multi_modal_agent.prompt_builder import MultiModalPrompt
from multi_modal_agent.response import UnifiedResponse


class MultiModalAgent:
    """High-level agent that accepts text, images, audio, and files.

    Each ``process_*`` method returns a :class:`UnifiedResponse` with extracted
    content, metadata, and a confidence score.

    Args:
        name: A human-readable identifier for this agent instance.
        default_image_max_side: Default max dimension when resizing images.
    """

    def __init__(self, name: str = "multi-modal-agent", default_image_max_side: int = 1024) -> None:
        self.name = name
        self.default_image_max_side = default_image_max_side
        self._image_processor = ImageProcessor()
        self._file_handler = FileHandler()
        self._audio_handler = AudioHandler()

    # ------------------------------------------------------------------
    # Text
    # ------------------------------------------------------------------

    def process_text(self, text: str) -> UnifiedResponse:
        """Process a plain-text input.

        Returns a :class:`UnifiedResponse` echoing the text with basic
        statistics in ``structured_data``.
        """
        word_count = len(text.split())
        char_count = len(text)
        return UnifiedResponse(
            text=text,
            structured_data={
                "type": "text",
                "word_count": word_count,
                "char_count": char_count,
            },
            confidence=1.0,
            sources=["text_input"],
        )

    # ------------------------------------------------------------------
    # Image
    # ------------------------------------------------------------------

    def process_image(
        self,
        path: str | Path,
        *,
        max_side: int | None = None,
    ) -> UnifiedResponse:
        """Load an image, resize it, and return metadata + base64 payload.

        Args:
            path: Path to the image file.
            max_side: Optional override for the maximum dimension.

        Returns:
            A :class:`UnifiedResponse` whose ``structured_data`` contains
            ``base64``, ``metadata``, and ``description`` keys.
        """
        path = Path(path)
        max_side = max_side or self.default_image_max_side

        img = self._image_processor.load(path)
        resized = self._image_processor.resize(img, max_side=max_side)
        b64 = self._image_processor.to_base64(resized)
        metadata = self._image_processor.extract_metadata(path)
        description = self._image_processor.describe(path)

        return UnifiedResponse(
            text=description,
            structured_data={
                "type": "image",
                "base64": b64,
                "metadata": metadata,
                "description": description,
            },
            confidence=1.0,
            sources=[str(path)],
        )

    # ------------------------------------------------------------------
    # File
    # ------------------------------------------------------------------

    def process_file(self, path: str | Path) -> UnifiedResponse:
        """Detect a file's type and extract its text content.

        Supports PDF, CSV, JSON, and Markdown/text files.

        Returns:
            A :class:`UnifiedResponse` with extracted content in ``text``
            and raw data in ``structured_data``.
        """
        path = Path(path)
        mime = self._file_handler.detect_type(path)
        content: Any = None
        text = ""

        if mime == "application/pdf":
            text = self._file_handler.read_pdf_text(path)
            content = {"type": "pdf", "text": text}
        elif mime == "text/csv":
            rows = self._file_handler.read_csv(path)
            text = f"CSV with {len(rows)} rows and {len(rows[0]) if rows else 0} columns."
            content = {"type": "csv", "rows": rows, "row_count": len(rows)}
        elif mime == "application/json":
            data = self._file_handler.read_json(path)
            text = f"JSON document loaded ({type(data).__name__})."
            content = {"type": "json", "data": data}
        elif mime in ("text/markdown", "text/plain"):
            text = self._file_handler.read_markdown(path)
            content = {"type": "markdown", "text": text}
        else:
            text = f"Unsupported file type: {mime}"
            content = {"type": "unknown", "mime": mime}

        return UnifiedResponse(
            text=text,
            structured_data=content,
            confidence=1.0 if content and content.get("type") != "unknown" else 0.5,
            sources=[str(path)],
        )

    # ------------------------------------------------------------------
    # Audio
    # ------------------------------------------------------------------

    def process_audio_path(self, path: str | Path) -> UnifiedResponse:
        """Inspect an audio file and check transcription readiness.

        If the file is not a 16 kHz mono WAV, guidance on conversion is
        included in the response.

        Returns:
            A :class:`UnifiedResponse` with audio metadata in
            ``structured_data``.
        """
        path = Path(path)
        info = self._audio_handler.get_info(path)
        readiness = self._audio_handler.transcription_ready(path)

        summary_parts = [f"Audio: {path.name}", f"Format: {info.format}"]
        if info.duration_seconds is not None:
            summary_parts.append(f"Duration: {info.duration_seconds:.1f}s")
        if info.channels is not None:
            summary_parts.append(f"Channels: {info.channels}")
        if info.sample_rate is not None:
            summary_parts.append(f"Sample rate: {info.sample_rate} Hz")
        summary_parts.append(
            "Transcription ready" if readiness["ready"] else f"Not transcription-ready: {readiness['reason']}"
        )

        return UnifiedResponse(
            text=" | ".join(summary_parts),
            structured_data={
                "type": "audio",
                "info": {
                    "path": info.path,
                    "format": info.format,
                    "channels": info.channels,
                    "sample_rate": info.sample_rate,
                    "duration_seconds": info.duration_seconds,
                    "file_size_bytes": info.file_size_bytes,
                },
                "transcription_ready": readiness,
            },
            confidence=1.0 if readiness["ready"] else 0.7,
            sources=[str(path)],
        )
