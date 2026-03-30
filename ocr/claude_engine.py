import base64
import os
from pathlib import Path


def extract_text(image_path: str, prompt: str = None) -> str:
    """
    Extract text from image using Claude's vision capability.
    Excellent accuracy for complex layouts, mixed languages, handwriting.

    Requires: ANTHROPIC_API_KEY env var.
    """
    try:
        import anthropic
    except ImportError:
        raise ImportError("Install anthropic: pip install anthropic")

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "Set ANTHROPIC_API_KEY environment variable.\n"
            "Get it from: https://console.anthropic.com/settings/keys"
        )

    client = anthropic.Anthropic(api_key=api_key)

    suffix = Path(image_path).suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    media_type = media_type_map.get(suffix, "image/jpeg")

    with open(image_path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")

    if prompt is None:
        prompt = (
            "Look at this image carefully. "
            "If there is any underlined text, extract ONLY the underlined text exactly as it appears. "
            "If there is no underlined text, extract ALL text from the image exactly as it appears. "
            "Preserve the original language(s), formatting, and line breaks. "
            "Output only the extracted text — no commentary or explanation."
        )

    message = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            }
        ],
    )

    return message.content[0].text
