"""Register the PDF of a printed issue: check it, keep a copy, list it in printed-pdfs.csv.

uv run --no-project --with pymupdf --with ./pipeline python sources/add_pdf.py 400 <file.pdf> <where it was found>

The copy goes to materials/archives/print-2004-2016/ (not in git) under the name the site offers for download, and
its first and last pages, the covers, to materials/extracted/covers-pdf/ as <issue>-front.png and -back.png for the import.
A PDF of page images has no text to check: look at its cover and back cover, then add --scan.
Then re-import the issue and upload the file to the GitHub release "pdf" (docs/add-source.md).
"""

import csv
import hashlib
import re
import shutil
import sys
from pathlib import Path

import pymupdf
from paths import ARCHIVES, EXTRACTED
from PIL import Image
from sizinti.issues import issue
from sizinti.slugs import slugify

HERE = Path(__file__).resolve().parent
LIST = HERE / "printed-pdfs.csv"
FIELDS = ["issue", "file", "bytes", "pages", "sha256", "found_at"]
COVERS = EXTRACTED / "covers-pdf"
COVER_DPI = 150  # the embedded photos are 96 to 150 dpi; the text is vector and stays sharp
MAX_WHITE_EDGE = 60  # px: some PDFs have white around the cover
MIN_PAGES = 40  # the magazine had 52 pages with covers; fewer means an extract


def render(page: pymupdf.Page) -> Image.Image:
    """The page as an image, without the white strip some PDFs leave around the cover.

    Drawn 4 times larger without anti-aliasing, then scaled down: the 2008-2009 PDFs are cut into tiles,
    and anti-aliasing shows the seams between them as thin lines.
    """
    pymupdf.TOOLS.set_aa_level(0)
    pix = page.get_pixmap(dpi=COVER_DPI * 4)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).reduce(4)
    white = im.convert("L").point(lambda v: 255 if v > 250 else 0)
    w, h = im.size

    def strip(box) -> int:
        """How many lines from one edge are white: entirely, or 90% for the first 10."""
        for k in range(MAX_WHITE_EDGE):
            line = white.crop(box(k))
            if line.histogram()[255] < (0.9 if k < 10 else 1) * line.width * line.height:
                return k
        return MAX_WHITE_EDGE

    left, right = strip(lambda k: (k, 0, k + 1, h)), strip(lambda k: (w - 1 - k, 0, w - k, h))
    top, bottom = strip(lambda k: (0, k, w, k + 1)), strip(lambda k: (0, h - 1 - k, w, h - k))
    return im.crop((left, top, w - right, h - bottom))


def save_covers(doc: pymupdf.Document, number: int) -> None:
    """Render the first and last pages. The back cover prints the issue's DPP number, which ends in year/month."""
    page, iss = doc[-1], issue(number)
    COVERS.mkdir(parents=True, exist_ok=True)
    render(doc[0]).save(COVERS / f"{number}-front.png")
    target = COVERS / f"{number}-back.png"
    render(page).save(target)
    if re.search(rf"-{iss.year}/0?{iss.month}\b", page.get_text()):  # "2008/8" and "2009/01" both occur
        print(f"back cover: {target.name} (its DPP number matches the issue)")
    else:
        print(f"back cover: no matching DPP number on the last page. Look at {target}; delete it if it's an ad")


def main(number: int, pdf: Path, found_at: str, scan: bool) -> None:
    label = issue(number).label
    doc = pymupdf.open(pdf)
    text = " ".join(page.get_text() for page in doc).replace("İ", "i").lower()
    if len(doc) < MIN_PAGES:
        sys.exit(f"{pdf.name}: only {len(doc)} pages, not a whole issue")
    if scan and not text.strip():
        print("no text layer: the issue number is taken as checked by eye")
    elif label.lower() not in text or str(number) not in text:
        sys.exit(f"{pdf.name}: the text doesn't mention {number} and {label}; check the issue number")
    if doc.is_encrypted or doc.embfile_count():
        sys.exit(f"{pdf.name}: encrypted or with attached files; look at it by hand")

    name = f"sizinti-{number}-{slugify(label)}.pdf"
    target = ARCHIVES / "print-2004-2016" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if pdf.resolve() != target:
        shutil.copyfile(pdf, target)
    save_covers(doc, number)
    rows = {}
    if LIST.exists():
        with LIST.open(encoding="utf-8") as f:
            rows = {int(r["issue"]): r for r in csv.DictReader(f)}
    sha = hashlib.sha256(target.read_bytes()).hexdigest()
    rows[number] = dict(
        zip(FIELDS, [number, name, target.stat().st_size, len(doc), sha, found_at], strict=True)
    )
    with LIST.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows[n] for n in sorted(rows))
    print(f"{name}: {len(doc)} pages, {target.stat().st_size:,} bytes")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--scan"]
    if len(args) != 3:
        sys.exit(__doc__)
    main(int(args[0]), Path(args[1]), args[2], "--scan" in sys.argv)
