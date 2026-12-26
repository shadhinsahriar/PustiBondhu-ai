import base64
from pathlib import Path

ALLOWED = {".jpg", ".jpeg", ".png"}


def load_image(path: str) -> str:
    file = Path(path)
    if file.suffix.lower() not in ALLOWED:
        raise ValueError("Use a .jpg or .png image")
    return base64.b64encode(file.read_bytes()).decode()
