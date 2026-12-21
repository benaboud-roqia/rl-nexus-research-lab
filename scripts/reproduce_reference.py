"""Reproduce the original five experiments from the repository root."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "experiments"

if __name__ == "__main__":
    subprocess.run([sys.executable, "reproduce.py"], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "summarize.py"], cwd=ROOT, check=True)
