"""Register the PDF of a printed issue: check it, keep a copy, list it in printed-pdfs.csv.

uv run --no-project --with pymupdf --with ./pipeline python sources/add_pdf.py 400 <file.pdf> <where it was found>

The copy goes to archives/print-2004-2016/ (gitignored) under the name the site offers for download.
Then re-import the issue and upload the file to the GitHub release "pdf" (docs/add-source.md).
"""

import csv
import hashlib
import shutil
import sys
from pathlib import Path

import pymupdf
from sizinti.issues import issue
from sizinti.slugs import slugify

HERE = Path(__file__).resolve().parent
LIST = HERE / "printed-pdfs.csv"
FIELDS = ["issue", "file", "bytes", "pages", "sha256", "found_at"]
MIN_PAGES = 40  # the magazine had 52 pages with covers; fewer means an extract


def main(number: int, pdf: Path, found_at: str) -> None:
    label = issue(number).label
    doc = pymupdf.open(pdf)
    text = " ".join(page.get_text() for page in doc).replace("İ", "i").lower()
    if len(doc) < MIN_PAGES:
        sys.exit(f"{pdf.name}: only {len(doc)} pages, not a whole issue")
    if label.lower() not in text or str(number) not in text:
        sys.exit(f"{pdf.name}: the text doesn't mention {number} and {label}; check the issue number")
    if doc.is_encrypted or doc.embfile_count():
        sys.exit(f"{pdf.name}: encrypted or with attached files; look at it by hand")

    name = f"sizinti-{number}-{slugify(label)}.pdf"
    target = HERE / "archives" / "print-2004-2016" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if pdf.resolve() != target:
        shutil.copyfile(pdf, target)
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
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
