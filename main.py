"""news-image-20261127 entrypoint (Python 3.13, standard library only).

The finished front page ships in this repository as entry.png; this program
just copies it to the grader's output directory, so both grader runs write
byte-identical output. The image itself was drawn by render.py (Pillow,
build-time only) from the verified news of Friday 27 November 2026.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
SOURCE = HERE / "entry.png"

if not SOURCE.is_file():
    raise SystemExit(f"entry.png missing next to {__file__}")

OUT.mkdir(parents=True, exist_ok=True)
shutil.copyfile(SOURCE, OUT / "entry.png")
target = OUT / "entry.png"
if target.stat().st_size != SOURCE.stat().st_size:
    raise SystemExit("entry.png copy is incomplete")
if hashlib.sha256(target.read_bytes()).hexdigest() != hashlib.sha256(
    SOURCE.read_bytes()
).hexdigest():
    raise SystemExit("entry.png copy differs from the shipped image")
