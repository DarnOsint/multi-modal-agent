"""Example: Image analysis with the multi-modal agent.

Demonstrates loading an image, extracting metadata, generating a description,
and building a multi-modal prompt.
"""

from pathlib import Path

from multi_modal_agent import MultiModalAgent, ImageProcessor, MultiModalPrompt


def main() -> None:
    # --- Direct image processing ---
    processor = ImageProcessor()

    # Replace with a real image path to test.
    sample_path = Path("sample.jpg")

    if not sample_path.exists():
        print(f"[skip] {sample_path} not found — create a sample image to run this example.")
        print()
        _demo_with_agent()
        return

    img = processor.load(sample_path)
    print(f"Loaded image: {img.size[0]}x{img.size[1]}")

    resized = processor.resize(img, max_side=512)
    print(f"Resized to: {resized.size[0]}x{resized.size[1]}")

    b64 = processor.to_base64(resized)
    print(f"Base64 length: {len(b64)} chars")

    metadata = processor.extract_metadata(sample_path)
    print(f"Metadata: {metadata}")

    description = processor.describe(sample_path)
    print(f"Description: {description}")

    # --- Build a prompt with the image ---
    prompt = MultiModalPrompt()
    prompt.add_text("Describe what you see in this image.")
    prompt.add_image(b64, media_type="image/jpeg")
    messages = prompt.build_messages()
    print(f"\nBuilt {len(messages)} message(s) with {len(messages[0]['content'])} content block(s).")


def _demo_with_agent() -> None:
    """Show agent-level usage (without a real image file)."""
    agent = MultiModalAgent(name="image-demo")
    print("Agent created:", agent.name)
    print("Use agent.process_image('path/to/image.jpg') to analyse an image.")
    print()

    # Demonstrate prompt builder independently.
    prompt = MultiModalPrompt()
    prompt.add_text("Describe the contents of this image.")
    prompt.add_image("BASE64_PLACEHOLDER", media_type="image/png")
    messages = prompt.build_messages()
    print("Prompt messages preview:")
    for msg in messages:
        role = msg["role"]
        blocks = msg["content"]
        print(f"  [{role}] {len(blocks)} block(s)")
        for b in blocks:
            if b["type"] == "text":
                print(f"    text: {b['text'][:80]}")
            else:
                print(f"    image_url: (data URI, {len(b['image_url']['url'])} chars)")


if __name__ == "__main__":
    main()
