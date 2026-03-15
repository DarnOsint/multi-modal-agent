"""Audio handling utilities for the multi-modal agent."""

from __future__ import annotations

import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class AudioInfo:
    """Basic metadata about an audio file."""

    path: str
    format: str
    channels: int | None = None
    sample_rate: int | None = None
    duration_seconds: float | None = None
    file_size_bytes: int = 0


class AudioHandler:
    """Inspect audio files, convert to WAV, and prepare for transcription.

    WAV conversion requires ``ffmpeg`` to be installed on the system.
    """

    SUPPORTED_EXTENSIONS: set[str] = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac", ".wma"}

    @staticmethod
    def get_info(path: str | Path) -> AudioInfo:
        """Return basic metadata for the audio file at *path*.

        For WAV files, header data (channels, sample rate, duration) is read
        directly.  For other formats only the extension and file size are
        reported.

        Raises:
            FileNotFoundError: If *path* does not exist.
            ValueError: If the extension is not supported.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Audio file not found: {path}")
        ext = path.suffix.lower()
        if ext not in AudioHandler.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported audio format: {ext}")

        info = AudioInfo(
            path=str(path),
            format=ext.lstrip("."),
            file_size_bytes=path.stat().st_size,
        )

        if ext == ".wav":
            try:
                with wave.open(str(path), "rb") as wf:
                    info.channels = wf.getnchannels()
                    info.sample_rate = wf.getframerate()
                    frames = wf.getnframes()
                    if info.sample_rate:
                        info.duration_seconds = frames / info.sample_rate
            except wave.Error:
                pass  # Corrupted or non-standard WAV — leave fields as None.

        return info

    @staticmethod
    def to_wav_path(
        path: str | Path,
        output_dir: str | Path | None = None,
        sample_rate: int = 16000,
        mono: bool = True,
    ) -> Path:
        """Convert an audio file to WAV using ``ffmpeg``.

        Args:
            path: Source audio file.
            output_dir: Directory for the output file.  Defaults to the same
                directory as *path*.
            sample_rate: Target sample rate in Hz (default 16 000).
            mono: If ``True``, convert to single-channel audio.

        Returns:
            Path to the newly created ``.wav`` file.

        Raises:
            FileNotFoundError: If *path* does not exist.
            RuntimeError: If ``ffmpeg`` is not installed or the conversion fails.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Audio file not found: {path}")
        if shutil.which("ffmpeg") is None:
            raise RuntimeError(
                "ffmpeg is required for audio conversion. "
                "Install it with: brew install ffmpeg (macOS) or apt-get install ffmpeg (Linux)"
            )

        out_dir = Path(output_dir) if output_dir else path.parent
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{path.stem}_converted.wav"

        cmd: list[str] = [
            "ffmpeg", "-y", "-i", str(path),
            "-ar", str(sample_rate),
        ]
        if mono:
            cmd.extend(["-ac", "1"])
        cmd.append(str(out_path))

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg conversion failed: {result.stderr.strip()}")

        return out_path

    @staticmethod
    def transcription_ready(path: str | Path) -> dict[str, Any]:
        """Check whether an audio file is ready for transcription and return a status dict.

        Returns a dict with:
            - ``ready`` (bool): ``True`` if the file is a 16 kHz mono WAV.
            - ``path`` (str): Absolute path to the file.
            - ``reason`` (str | None): Explanation if not ready.
        """
        path = Path(path)
        if not path.exists():
            return {"ready": False, "path": str(path), "reason": "File not found."}

        ext = path.suffix.lower()
        if ext != ".wav":
            return {
                "ready": False,
                "path": str(path),
                "reason": f"Expected .wav but got {ext}. Convert with to_wav_path() first.",
            }

        try:
            with wave.open(str(path), "rb") as wf:
                channels = wf.getnchannels()
                rate = wf.getframerate()
                if channels != 1:
                    return {
                        "ready": False,
                        "path": str(path),
                        "reason": f"Expected mono (1 channel), got {channels} channels.",
                    }
                if rate != 16000:
                    return {
                        "ready": False,
                        "path": str(path),
                        "reason": f"Expected 16000 Hz sample rate, got {rate} Hz.",
                    }
        except wave.Error as exc:
            return {"ready": False, "path": str(path), "reason": f"Invalid WAV file: {exc}"}

        return {"ready": True, "path": str(path), "reason": None}
