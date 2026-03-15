"""Multi-Modal Agent — AI agent framework for text, image, audio, and file inputs."""

from multi_modal_agent.agent import MultiModalAgent
from multi_modal_agent.image import ImageProcessor
from multi_modal_agent.audio import AudioHandler
from multi_modal_agent.file_handler import FileHandler
from multi_modal_agent.prompt_builder import MultiModalPrompt
from multi_modal_agent.response import UnifiedResponse

__all__ = [
    "MultiModalAgent",
    "ImageProcessor",
    "AudioHandler",
    "FileHandler",
    "MultiModalPrompt",
    "UnifiedResponse",
]

__version__ = "0.1.0"
