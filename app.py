import base64
import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="OCR API", version="1.0.0")

API_KEY = os.environ.get("API_KEY")


def verify_api_key(x_api_key: str = Header(...)):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API_KEY not configured on server.")
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key.")


class OCRRequest(BaseModel):
    image_base64: str
    languages: list[str] = ["en"]  # only used by easyocr


def decode_image_to_temp(image_base64: str) -> str:
    """Decode base64 image and write to a temp file. Returns temp file path.
    Accepts both raw base64 and data URL format (data:image/...;base64,...).
    """
    # Strip data URL prefix if present: data:image/png;base64,<data>
    if "," in image_base64 and image_base64.startswith("data:"):
        image_base64 = image_base64.split(",", 1)[1]

    try:
        image_bytes = base64.b64decode(image_base64)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid base64 image data.")

    # Detect format from magic bytes
    if image_bytes[:4] == b"\x89PNG":
        suffix = ".png"
    elif image_bytes[:2] == b"\xff\xd8":
        suffix = ".jpg"
    elif image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP":
        suffix = ".webp"
    elif image_bytes[:6] in (b"GIF87a", b"GIF89a"):
        suffix = ".gif"
    else:
        suffix = ".jpg"

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(image_bytes)
    tmp.close()
    return tmp.name


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ocr/easyocr", dependencies=[Depends(verify_api_key)])
def ocr_easyocr(body: OCRRequest):
    from ocr.easyocr_engine import extract_text

    tmp_path = decode_image_to_temp(body.image_base64)
    try:
        text = extract_text(tmp_path, languages=body.languages)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return JSONResponse({"data": {"text": text}})


@app.post("/ocr/google", dependencies=[Depends(verify_api_key)])
def ocr_google(body: OCRRequest):
    from ocr.google_vision_engine import extract_text

    tmp_path = decode_image_to_temp(body.image_base64)
    try:
        text = extract_text(tmp_path)
    except EnvironmentError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return JSONResponse({"data": {"text": text}})


@app.post("/ocr/claude", dependencies=[Depends(verify_api_key)])
def ocr_claude(body: OCRRequest):
    from ocr.claude_engine import extract_text

    tmp_path = decode_image_to_temp(body.image_base64)
    try:
        text = extract_text(tmp_path)
    except EnvironmentError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return JSONResponse({"data": {"text": text}})
