"""Multi-modal prompt builder for composing LLM messages."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class _ContentBlock:
    """Internal representation of a single content block."""
    role: str
    kind: str  # "text", "image", "file"
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


class MultiModalPrompt:
    """Compose prompts that combine text, images, and file content.

    Usage::

        prompt = MultiModalPrompt()
        prompt.add_text("Describe this image.")
        prompt.add_image(base64_string, media_type="image/png")
        prompt.add_file_content("report.csv", csv_text)
        messages = prompt.build_messages()
    """

    def __init__(self) -> None:
        self._blocks: list[_ContentBlock] = []

    def add_text(self, text: str, *, role: str = "user") -> "MultiModalPrompt":
        """Append a plain-text content block.

        Args:
            text: The text content.
            role: Message role (default ``"user"``).

        Returns:
            ``self`` for fluent chaining.
        """
        self._blocks.append(_ContentBlock(role=role, kind="text", content=text))
        return self

    def add_image(
        self,
        base64_data: str,
        *,
        media_type: str = "image/png",
        role: str = "user",
    ) -> "MultiModalPrompt":
        """Append a base64-encoded image content block.

        Args:
            base64_data: Base64-encoded image bytes.
            media_type: MIME type of the image (default ``"image/png"``).
            role: Message role (default ``"user"``).

        Returns:
            ``self`` for fluent chaining.
        """
        self._blocks.append(
            _ContentBlock(
                role=role,
                kind="image",
                content=base64_data,
                metadata={"media_type": media_type},
            )
        )
        return self

    def add_file_content(
        self,
        filename: str,
        content: str,
        *,
        role: str = "user",
    ) -> "MultiModalPrompt":
        """Append extracted file content as a text block.

        The content is wrapped with the filename for context.

        Args:
            filename: Original filename (used as a label).
            content: Extracted text content of the file.
            role: Message role (default ``"user"``).

        Returns:
            ``self`` for fluent chaining.
        """
        wrapped = f"[File: {filename}]\n{content}"
        self._blocks.append(
            _ContentBlock(
                role=role,
                kind="file",
                content=wrapped,
                metadata={"filename": filename},
            )
        )
        return self

    def build_messages(self) -> list[dict[str, Any]]:
        """Build a list of message dicts suitable for LLM API calls.

        Text and file blocks become ``{"type": "text", ...}`` entries.
        Image blocks become ``{"type": "image_url", ...}`` entries with a
        ``data:`` URI.

        Returns:
            A list of message dicts grouped by role, each containing a
            ``content`` list of typed blocks.
        """
        if not self._blocks:
            return []

        messages: list[dict[str, Any]] = []
        current_role: str | None = None
        current_parts: list[dict[str, Any]] = []

        for block in self._blocks:
            if block.role != current_role:
                if current_parts:
                    messages.append({"role": current_role, "content": current_parts})
                current_role = block.role
                current_parts = []

            if block.kind in ("text", "file"):
                current_parts.append({"type": "text", "text": block.content})
            elif block.kind == "image":
                media_type = block.metadata.get("media_type", "image/png")
                current_parts.append(
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{media_type};base64,{block.content}",
                        },
                    }
                )

        if current_parts:
            messages.append({"role": current_role, "content": current_parts})

        return messages
