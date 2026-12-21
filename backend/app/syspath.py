import sys
from pathlib import Path

from .config import settings


def ensure_experiments_path() -> Path:
    path = Path(settings.nexus_experiments_dir).resolve()
    text = str(path)
    if text not in sys.path:
        sys.path.insert(0, text)
    return path
