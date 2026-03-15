# Multi-Modal Agent

An AI agent framework with built-in support for text, image, audio, and file inputs.

## 💖 Support This Project — Donations Keep It Free!

If you find this project useful, please consider supporting its development:

- **BTC**: `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **SOL**: `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Your support helps keep this project free and actively maintained.

---

## Features

- **Text Processing** — Parse, analyze, and build prompts from text inputs.
- **Image Processing** — Load, resize, convert to base64, and extract metadata from images.
- **Audio Handling** — Inspect audio files, convert to WAV, and prepare for transcription.
- **File Handling** — Read PDFs, CSVs, JSON, and Markdown files with automatic type detection.
- **Unified Response** — Consistent response model with structured data, confidence scores, and source tracking.
- **Prompt Builder** — Compose multi-modal prompts combining text, images, and file content.

## Quick Start

```python
from multi_modal_agent import MultiModalAgent

agent = MultiModalAgent(name="my-agent")

# Process text
response = agent.process_text("Summarize this document.")

# Process an image
response = agent.process_image("photo.jpg")

# Process a file (PDF, CSV, JSON, Markdown)
response = agent.process_file("report.pdf")

# Process audio
response = agent.process_audio_path("recording.wav")
```

## Installation

```bash
pip install -r requirements.txt
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Project Structure

```
multi-modal-agent/
├── multi_modal_agent/
│   ├── __init__.py
│   ├── agent.py           # MultiModalAgent orchestrator
│   ├── image.py            # Image loading, resizing, base64, metadata
│   ├── audio.py            # Audio info, WAV conversion, transcription prep
│   ├── file_handler.py     # PDF, CSV, JSON, Markdown readers
│   ├── prompt_builder.py   # Multi-modal prompt composition
│   └── response.py         # Unified response model
├── examples/
│   ├── image_analysis.py
│   └── document_processing.py
├── requirements.txt
├── LICENSE
├── INSTALL.md
└── README.md
```

## Examples

See the `examples/` directory for working usage examples:

- **Image Analysis**: Load an image, extract metadata, and describe it.
- **Document Processing**: Read various file formats and build prompts.

## License

MIT License. See [LICENSE](LICENSE) for details.
