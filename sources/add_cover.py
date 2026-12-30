"""Register a cover found on its own: save its image and list it in covers-found.csv.

uv run --no-project --with pymupdf --with ./pipeline python sources/add_cover.py 421 front <file> - <where found>

<file> is an image or a one-page PDF. After it comes a note on what is weak about the image, shown under
the cover: thumbnail, no-text, no-logo (back covers only: the artwork before the logo and barcode were
added), or "-" for a good cover. A front cover without the magazine's logo is not used.
Re-import the issue afterwards. Covers from the issue's own PDF (add_pdf.py) win over these.
"""

import csv
import sys
from pathlib import Path

import pymupdf
from add_pdf import render
from paths import EXTRACTED
from PIL import Image

HERE = Path(__file__).resolve().parent
LIST = HERE / "covers-found.csv"
IMAGES = EXTRACTED / "covers-found"
FIELDS = ["issue", "side", "note", "found_at"]


def main(number: int, side: str, file: Path, note: str, found_at: str) -> None:
    if side not in ("front", "back") or note not in ("-", "thumbnail", "no-text", "no-logo"):
        sys.exit(__doc__)
    if side == "front" and note == "no-logo":
        sys.exit("A front cover without the magazine's logo is not used.")
    if file.suffix.lower() == ".pdf":
        doc = pymupdf.open(file)
        if len(doc) != 1:
            sys.exit(f"{file.name}: {len(doc)} pages, expected one cover")
        im = render(doc[0])
    else:
        im = Image.open(file).convert("RGB")
    IMAGES.mkdir(parents=True, exist_ok=True)
    im.save(IMAGES / f"{number}-{side}.png")
    with LIST.open(encoding="utf-8") as f:
        rows = {(int(r["issue"]), r["side"]): r for r in csv.DictReader(f)}
    note = "" if note == "-" else note
    rows[number, side] = dict(zip(FIELDS, [number, side, note, found_at], strict=True))
    with LIST.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows[k] for k in sorted(rows))
    print(f"{number} {side}: {im.width}x{im.height} {note}")


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(int(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4], sys.argv[5])
