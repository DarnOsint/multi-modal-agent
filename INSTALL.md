# Installation Guide

## Prerequisites

- Python 3.10 or higher
- pip package manager

## Setup

1. **Clone the repository**:

```bash
git clone https://github.com/DarnOsint/multi-modal-agent.git
cd multi-modal-agent
```

2. **Create a virtual environment** (recommended):

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate     # Windows
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

## Optional Dependencies

For full audio support (WAV conversion), install `ffmpeg`:

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows (via chocolatey)
choco install ffmpeg
```

For PDF reading, install `PyPDF2`:

```bash
pip install PyPDF2
```

## Verify Installation

```python
from multi_modal_agent import MultiModalAgent

agent = MultiModalAgent(name="test")
response = agent.process_text("Hello, world!")
print(response.text)
```

If no errors appear, the installation is complete.
