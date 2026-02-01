import os, hashlib
from typing import Tuple

STORAGE_ROOT = "storage/uploads"

def ensure_dirs():
    os.makedirs(STORAGE_ROOT, exist_ok=True)

def save_bytes(data: bytes, filename_hint: str) -> tuple[str, int, str]:
    ensure_dirs()
    # sanitize filename
    name = filename_hint.replace("/", "_").replace("\\", "_")
    path = os.path.join(STORAGE_ROOT, name)
    with open(path, "wb") as f:
        f.write(data)
    size = os.path.getsize(path)
    sha = hashlib.sha256(data).hexdigest()
    return path, size, sha
