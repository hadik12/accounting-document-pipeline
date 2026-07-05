from pathlib import Path

import fitz
from google.genai import types

SUPPORTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".pdf"}
PDF_RENDER_DPI = 200


def load_parts(path: Path) -> list[types.Part]:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ValueError(f"unsupported file type '{suffix}'")
    if suffix == ".pdf":
        parts = []
        with fitz.open(path) as doc:
            for page in doc:
                pix = page.get_pixmap(dpi=PDF_RENDER_DPI)
                parts.append(types.Part.from_bytes(data=pix.tobytes("png"), mime_type="image/png"))
        if not parts:
            raise ValueError("PDF has no pages")
        return parts
    mime = "image/png" if suffix == ".png" else "image/jpeg"
    return [types.Part.from_bytes(data=path.read_bytes(), mime_type=mime)]
