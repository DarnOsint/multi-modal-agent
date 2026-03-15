"""Example: Document processing with the multi-modal agent.

Demonstrates reading various file formats (JSON, CSV, Markdown) and
building multi-modal prompts from their content.
"""

import json
import tempfile
from pathlib import Path

from multi_modal_agent import MultiModalAgent, FileHandler, MultiModalPrompt


def main() -> None:
    agent = MultiModalAgent(name="doc-demo")
    handler = FileHandler()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # --- JSON ---
        json_path = tmp / "data.json"
        json_path.write_text(json.dumps({"title": "Report", "score": 42, "tags": ["ai", "ml"]}))

        print("=== JSON ===")
        response = agent.process_file(json_path)
        print(f"Text   : {response.text}")
        print(f"Data   : {response.structured_data}")
        print(f"Conf.  : {response.confidence}")
        print()

        # --- CSV ---
        csv_path = tmp / "metrics.csv"
        csv_path.write_text("name,value\nalpha,0.9\nbeta,0.85\ngamma,0.78\n")

        print("=== CSV ===")
        response = agent.process_file(csv_path)
        print(f"Text   : {response.text}")
        print(f"Rows   : {response.structured_data.get('row_count', 'n/a')}")
        print(f"Conf.  : {response.confidence}")
        print()

        # --- Markdown ---
        md_path = tmp / "notes.md"
        md_path.write_text("# Meeting Notes\n\n- Discussed roadmap\n- Agreed on Q2 goals\n")

        print("=== Markdown ===")
        response = agent.process_file(md_path)
        print(f"Text   : {response.text[:80]}...")
        print(f"Conf.  : {response.confidence}")
        print()

        # --- File type detection ---
        print("=== Type Detection ===")
        for p in [json_path, csv_path, md_path]:
            print(f"  {p.name:20s} -> {handler.detect_type(p)}")
        print()

        # --- Build a prompt from file content ---
        print("=== Multi-Modal Prompt ===")
        prompt = MultiModalPrompt()
        prompt.add_text("Summarise the following documents.")

        csv_content = csv_path.read_text()
        prompt.add_file_content("metrics.csv", csv_content)

        md_content = md_path.read_text()
        prompt.add_file_content("notes.md", md_content)

        messages = prompt.build_messages()
        for msg in messages:
            role = msg["role"]
            blocks = msg["content"]
            print(f"  [{role}] {len(blocks)} block(s)")
            for b in blocks:
                preview = b.get("text", "")[:60]
                print(f"    {b['type']}: {preview}...")


if __name__ == "__main__":
    main()
