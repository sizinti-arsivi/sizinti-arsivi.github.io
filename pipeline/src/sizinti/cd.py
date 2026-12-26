"""Read one source CD: its Access database (sizinti.mdb) and image folders.

Each CD covers five volumes. Article IDs are unique within a CD, not across CDs.
"""

import os
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from access_parser import AccessParser


def to_int(value) -> int | None:
    """Normalize the number formats access-parser returns.

    - int / float as is
    - str, sometimes with a trailing dot: "252."
    - Access "Numeric" columns as 17 raw bytes: byte 0 is the sign (0x80 = negative), then a 128-bit
      integer stored as four 32-bit little-endian words, most significant word first. Our columns
      have no decimals, so the scale is ignored.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        raise TypeError("unexpected bool")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, (bytes, bytearray)):
        if len(value) != 17:
            raise ValueError(f"expected 17-byte Numeric, got {len(value)} bytes")
        n = 0
        for i in range(4):
            n = (n << 32) | int.from_bytes(value[1 + 4 * i : 5 + 4 * i], "little")
        return -n if value[0] & 0x80 else n
    s = str(value).strip().rstrip(".")
    if s == "" or s.upper() == "NULL":
        return None
    return int(float(s))


def clean_text(value) -> str | None:
    """Strip text values; treat "", "0" and the string "NULL" as missing."""
    if value is None:
        return None
    s = str(value).strip()
    return None if s in ("", "0") or s.upper() == "NULL" else s


def _loose(key: str) -> str:
    """Path key with zero-padded folder numbers ("21/01/" → "21/1/") and repeated spaces collapsed."""
    key = re.sub(r"\s+", " ", key)
    return "/".join(p.lstrip("0") or "0" if p.isdigit() else p for p in key.split("/"))


@dataclass(frozen=True)
class CdArticle:
    id: int
    title: str
    author_id: int
    category_id: int | None
    issue: int
    month: int | None
    year: int | None
    volume: int | None
    page: int | None  # printed page number; None when the source has 0
    html: str
    audio: str | None


@dataclass(frozen=True)
class CdIssue:
    number: int
    volume: int
    month: int
    year: int
    cover_front: Path | None
    cover_back: Path | None


@dataclass(frozen=True)
class CdCategory:
    id: int
    name: str
    parent_id: int | None


class Cd:
    def __init__(self, root: Path):
        self.root = Path(root)
        self._db = AccessParser(str(self.root / "sizinti.mdb"))

    def _rows(self, table: str) -> list[dict]:
        cols = self._db.parse_table(table)
        return [dict(zip(cols, values, strict=True)) for values in zip(*cols.values(), strict=True)]

    @cached_property
    def articles(self) -> list[CdArticle]:
        out = []
        for r in self._rows("yazilar"):
            out.append(
                CdArticle(
                    id=to_int(r["ID"]),
                    title=r["BASLIK"] or "",
                    author_id=to_int(r["YAZAR"]),
                    category_id=to_int(r["KATEGORI"]),
                    issue=to_int(r["SAYI"]),
                    month=to_int(r["AY"]),
                    year=to_int(r["YIL"]),
                    volume=to_int(r["CILTNO"]),
                    page=to_int(r["SAYFA"]) or None,
                    html=r["METIN"] or "",
                    audio=clean_text(r["SES"]),
                )
            )
        return out

    @cached_property
    def authors(self) -> dict[int, str]:
        """Author ID → name as stored, e.g. "Arif Sarsılmaz, Prof.Dr."."""
        return {to_int(r["ID"]): (r["ADI"] or "").strip() for r in self._rows("yazarlar")}

    @cached_property
    def categories(self) -> dict[int, CdCategory]:
        out = {}
        for r in self._rows("kategoriler"):
            cid, parent = to_int(r["ID"]), to_int(r["ust"])
            out[cid] = CdCategory(cid, (r["KATEGORI"] or "").strip(), parent or None)
        return out

    @cached_property
    def issues(self) -> dict[int, CdIssue]:
        out = {}
        for r in self._rows("sayilar"):
            n = to_int(r["SAYINO"])
            out[n] = CdIssue(
                number=n,
                volume=to_int(r["CILTNO"]),
                month=to_int(r["AY"]),
                year=to_int(r["YIL"]),
                cover_front=self.find_file("resimler/" + (r["ONKAPAK"] or "")) if r["ONKAPAK"] else None,
                cover_back=self.find_file("resimler/" + (r["ARKAKAPAK"] or "")) if r["ARKAKAPAK"] else None,
            )
        return out

    def articles_in_issue(self, issue: int) -> list[CdArticle]:
        return [a for a in self.articles if a.issue == issue]

    # Image paths in the data mix "\" and "/" and letter case ("Resimler/" vs "resimler\").
    @cached_property
    def _files(self) -> dict[str, Path]:
        index = {}
        for dirpath, _, filenames in os.walk(self.root):
            for f in filenames:
                p = Path(dirpath) / f
                index[p.relative_to(self.root).as_posix().lower()] = p
        return index

    def find_file(self, ref: str) -> Path | None:
        """Resolve a path as written in the data to the real file.

        Ignores slash direction and letter case, repeated slashes ("resimler//13/9/6.jpg") and leading
        zeros in folder names ("10/01/16.JPG" for "10/1/16.JPG"), repeated spaces in file names, and a web
        server prefix ("http://localhost/Cilt18-2/resimler/18/4/66.JPG").
        """
        key = re.sub(r"/+", "/", re.sub(r"^\./", "", ref.strip().replace("\\", "/"))).lower()
        key = re.sub(r"^https?:/[^/]*/(?:[^/]+/)*?(?=resimler/)", "", key)
        if key in self._files:
            return self._files[key]
        return self._files.get(_loose(key)) or self._loose_index.get(_loose(key))

    @cached_property
    def _loose_index(self) -> dict[str, Path]:
        """The file index keyed by `_loose` paths."""
        return {_loose(k): v for k, v in self._files.items()}
