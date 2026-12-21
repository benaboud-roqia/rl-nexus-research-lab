"""Rebuild all five experiments from the repository root."""

import subprocess
import sys

if __name__ == "__main__":
    for seed in (7, 42, 91):
        for args in [
            ["reasoning/train.py"],
            ["control.py", "iomt"],
            ["control.py", "glove"],
            ["agents/train.py"],
            ["control.py", "energy"],
        ]:
            subprocess.run([sys.executable, *args, "--seed", str(seed)], check=True)
