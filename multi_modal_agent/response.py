"""Unified response model for all multi-modal agent outputs."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class UnifiedResponse(BaseModel):
    """Standardised response returned by every processing method.

    Attributes:
        text: Human-readable summary or result text.
        structured_data: Optional machine-readable payload (dict, list, etc.).
        confidence: Confidence score between 0.0 and 1.0.
        sources: List of source identifiers (file paths, URLs, etc.).
    """

    text: str = ""
    structured_data: dict[str, Any] | list[Any] | None = Field(default=None)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    sources: list[str] = Field(default_factory=list)

    def is_high_confidence(self, threshold: float = 0.8) -> bool:
        """Return True if the confidence meets or exceeds *threshold*."""
        return self.confidence >= threshold

    def __str__(self) -> str:
        return self.text
