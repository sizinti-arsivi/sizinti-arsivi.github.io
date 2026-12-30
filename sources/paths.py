"""Where the big files are. They are not in git: see sources/README.md.

By default two folders above this repository (<project>/repos/<this repository> and <project>/materials).
Set SIZINTI_MATERIALS to keep them somewhere else.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # this repository
MATERIALS = Path(os.environ.get("SIZINTI_MATERIALS") or ROOT / "../../materials").resolve()
ARCHIVES = MATERIALS / "archives"  # original files as received
EXTRACTED = MATERIALS / "extracted"  # one folder per archive, and the covers taken from PDFs
