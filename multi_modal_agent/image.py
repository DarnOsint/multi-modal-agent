"""Image processing utilities for the multi-modal agent."""

from __future__ import annotations

import base64
import io
from pathlib import Path
from typing import Any

from PIL import Image, ExifTags


class ImageProcessor:
    """Load, transform, and inspect images.

    Usage::

        proc = ImageProcessor()
        img = proc.load("photo.jpg")
        thumb = proc.resize(img, max_side=512)
        b64 = proc.to_base64(thumb)
        meta = proc.extract_metadata("photo.jpg")
    """

    # Supported file extensions (lowercase, with dot).
    SUPPORTED_EXTENSIONS: set[str] = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}

    @staticmethod
    def load(path: str | Path) -> Image.Image:
        """Open an image file and return a PIL Image.

        Args:
            path: Filesystem path to the image.

        Returns:
            A PIL ``Image`` instance (RGB mode).

        Raises:
            FileNotFoundError: If *path* does not exist.
            ValueError: If the file extension is not supported.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {path}")
        if path.suffix.lower() not in ImageProcessor.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported image format: {path.suffix}")
        img = Image.open(path)
        img.load()  # Force read so the file handle can be closed.
        return img.convert("RGB")

    @staticmethod
    def resize(image: Image.Image, max_side: int = 1024) -> Image.Image:
        """Resize *image* so its longest side is at most *max_side* pixels.

        Aspect ratio is preserved.  If the image is already small enough it is
        returned unchanged.
        """
        w, h = image.size
        if max(w, h) <= max_side:
            return image
        scale = max_side / max(w, h)
        new_size = (int(w * scale), int(h * scale))
        return image.resize(new_size, Image.LANCZOS)

    @staticmethod
    def to_base64(image: Image.Image, fmt: str = "PNG") -> str:
        """Encode a PIL Image as a base64 string.

        Args:
            image: The PIL Image to encode.
            fmt: Image format for encoding (default ``"PNG"``).

        Returns:
            Base64-encoded string of the image bytes.
        """
        buffer = io.BytesIO()
        image.save(buffer, format=fmt)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    @staticmethod
    def extract_metadata(path: str | Path) -> dict[str, Any]:
        """Return EXIF and basic metadata for the image at *path*.

        Returns a dict with keys ``width``, ``height``, ``format``, ``mode``,
        and an ``exif`` sub-dict when EXIF data is available.
        """
        path = Path(path)
        img = Image.open(path)
        meta: dict[str, Any] = {
            "width": img.width,
            "height": img.height,
            "format": img.format,
            "mode": img.mode,
        }
        exif_data = img.getexif()
        if exif_data:
            exif: dict[str, Any] = {}
            for tag_id, value in exif_data.items():
                tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                try:
                    exif[tag_name] = str(value)
                except Exception:
                    exif[tag_name] = repr(value)
            meta["exif"] = exif
        return meta

    @staticmethod
    def describe(path: str | Path) -> str:
        """Return a short textual description of the image at *path*.

        This provides a deterministic summary based on metadata (dimensions,
        format, colour mode).  For AI-generated captions, feed the base64
        output to a vision model.
        """
        meta = ImageProcessor.extract_metadata(path)
        parts = [
            f"Image: {Path(path).name}",
            f"Dimensions: {meta['width']}x{meta['height']}",
            f"Format: {meta.get('format', 'unknown')}",
            f"Mode: {meta.get('mode', 'unknown')}",
        ]
        if "exif" in meta:
            parts.append(f"EXIF tags: {len(meta['exif'])}")
        return " | ".join(parts)
