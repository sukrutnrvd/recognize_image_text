import base64
import json
import os
import tempfile
from pathlib import Path


def _get_client():
    """
    Build a Vision client from either:
      - GOOGLE_CREDENTIALS_JSON  (env var containing the raw JSON string)  ← Railway
      - GOOGLE_APPLICATION_CREDENTIALS  (env var pointing to a JSON file)  ← local
    """
    from google.cloud import vision
    from google.oauth2 import service_account

    raw_json = os.environ.get("GOOGLE_CREDENTIALS_JSON")
    if raw_json:
        info = json.loads(raw_json)
        credentials = service_account.Credentials.from_service_account_info(
            info,
            scopes=["https://www.googleapis.com/auth/cloud-platform"],
        )
        return vision.ImageAnnotatorClient(credentials=credentials)

    file_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if file_path:
        return vision.ImageAnnotatorClient()

    raise EnvironmentError(
        "Google Vision credentials not found. Set either:\n"
        "  GOOGLE_CREDENTIALS_JSON — raw service account JSON string (Railway)\n"
        "  GOOGLE_APPLICATION_CREDENTIALS — path to service account JSON file (local)"
    )


def extract_text(image_path: str) -> str:
    """
    Extract text from image using Google Cloud Vision API.
    Supports 100+ languages automatically.
    """
    try:
        from google.cloud import vision
    except ImportError:
        raise ImportError("Install google-cloud-vision: pip install google-cloud-vision")

    client = _get_client()

    with open(image_path, "rb") as f:
        content = f.read()

    image = vision.Image(content=content)
    response = client.document_text_detection(image=image)

    if response.error.message:
        raise RuntimeError(f"Google Vision API error: {response.error.message}")

    return response.full_text_annotation.text
