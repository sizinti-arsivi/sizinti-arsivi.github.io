"""Issue numbering and where each issue lives in the sources.

Volumes run February → January: issue 1 = February 1979 (cilt 1), issue 252 = January 2000 (cilt 21).
"""

import re
from dataclasses import dataclass
from pathlib import Path

FIRST_YEAR = 1979
AYLAR = [
    "Ocak",
    "Şubat",
    "Mart",
    "Nisan",
    "Mayıs",
    "Haziran",
    "Temmuz",
    "Ağustos",
    "Eylül",
    "Ekim",
    "Kasım",
    "Aralık",
]


@dataclass(frozen=True)
class Issue:
    number: int
    volume: int
    month: int
    year: int

    @property
    def label(self) -> str:
        """Month and year as the EPUBs and the magazine write it, e.g. "Ocak 2000"."""
        return f"{AYLAR[self.month - 1]} {self.year}"


def issue(number: int) -> Issue:
    if number < 1:
        raise ValueError(f"issue numbers start at 1, got {number}")
    volume, index = divmod(number - 1, 12)
    month = (index + 1) % 12 + 1  # index 0 → February, index 11 → January
    year = FIRST_YEAR + volume + (1 if month == 1 else 0)
    return Issue(number, volume + 1, month, year)


def issue_number(year: int, month: int) -> int:
    """Inverse of issue(): Ocak 2000 → 252."""
    if month == 1:
        return (year - FIRST_YEAR) * 12
    return (year - FIRST_YEAR) * 12 + month - 1


def parse_label(label: str) -> tuple[int, int] | None:
    """ "Ocak 2000" → (2000, 1)."""
    m = re.fullmatch(r"\s*(\w+)\s+(\d{4})\s*", label)
    if not m or m[1] not in AYLAR:
        return None
    return int(m[2]), AYLAR.index(m[1]) + 1


def cd_folder(sources: Path, volume: int) -> Path | None:
    """The extracted CD (cd-AA-BB) that holds a volume, if we have it."""
    for d in sorted(sources.glob("cd-*")):
        m = re.fullmatch(r"cd-(\d+)-(\d+)", d.name)
        if m and int(m[1]) <= volume <= int(m[2]):
            return d
    return None


def epub_folder(sources: Path, year: int) -> Path | None:
    """The extracted EPUB (epub-YYYY-YYYY) that covers a calendar year, if we have it."""
    for d in sorted(sources.glob("epub-*")):
        m = re.fullmatch(r"epub-(\d{4})-(\d{4})", d.name)
        if m and int(m[1]) <= year <= int(m[2]):
            return d
    return None


COVERS_2004_2016 = (
    "covers-2004-2016"  # front covers of the EPUB-only issues, recovered via the Wayback Machine
)


def cover_folder(sources: Path) -> Path | None:
    """materials/extracted/covers-2004-2016 (<issue>.webp + index.csv), if we have it."""
    d = sources / COVERS_2004_2016
    return d if d.is_dir() else None
