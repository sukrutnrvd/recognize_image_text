import easyocr
from pathlib import Path

# All languages supported by EasyOCR
SUPPORTED_LANGS = [
    "abq", "ady", "af", "ang", "ar", "as", "ava", "az", "be", "bg", "bh", "bho",
    "bn", "bs", "ch_sim", "ch_tra", "che", "cs", "cy", "da", "dar", "de", "en",
    "es", "et", "fa", "fr", "ga", "gom", "hi", "hr", "hu", "id", "inh", "is",
    "it", "ja", "kbd", "kn", "ko", "ku", "la", "lbe", "lez", "lt", "lv", "mah",
    "mai", "mi", "mn", "mr", "ms", "mt", "ne", "new", "nl", "no", "oc", "pi",
    "pl", "pt", "ro", "ru", "rs_cyrillic", "rs_latin", "sck", "sk", "sl", "sq",
    "sv", "sw", "ta", "tab", "te", "th", "tjk", "tl", "tr", "ug", "uk", "ur",
    "uz", "vi"
]

def extract_text(image_path: str, languages: list[str] = None, detail: bool = False) -> str:
    """
    Extract text from image using EasyOCR.

    Args:
        image_path: Path to image file
        languages: List of language codes (default: ["en"]).
                   Max ~4-5 languages recommended for performance.
        detail: If True, returns bounding boxes and confidence scores too

    Returns:
        Extracted text as string, or detailed results if detail=True
    """
    if languages is None:
        languages = ["en"]

    reader = easyocr.Reader(languages, gpu=False)
    results = reader.readtext(image_path)

    if detail:
        return results

    return "\n".join([text for (_, text, _) in results])
