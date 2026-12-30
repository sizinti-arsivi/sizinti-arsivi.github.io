"""Where things are: this repository, and the source files that are not in git (as in sources/paths.py)."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # repository root
MATERIALS = Path(os.environ.get("SIZINTI_MATERIALS") or ROOT / "../../materials").resolve()
EXTRACTED = MATERIALS / "extracted"  # the extracted CDs and EPUBs
LISTS = ROOT / "sources"  # what we know about the files: printed-pdfs.csv, audio.csv, covers-found.csv…
