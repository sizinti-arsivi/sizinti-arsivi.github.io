"""Merge a CD article with its EPUB counterpart into one record.

The CD is primary (text, page, images, issue). The EPUB adds what the CD lacks: the author where the CD
has none or the house byline "SIZINTI", the section label, republication notes and gloss markers.
Every merged field records its source.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

from .cd import CdArticle, CdCategory
from .epub import EpubArticle
from .issues import AYLAR, issue_number
from .slugs import match_key

HOUSE = "Sızıntı"  # the magazine's own byline
SECTION_BY_CATEGORY = {1: "basyazi", 4: "olcu", 20: "kalbin-zumrut-tepeleri"}
SECTION_BY_LABEL = {
    "BAŞYAZI": "basyazi",
    "ÖLÇÜ": "olcu",
    "ÖLÇÜ VEYA YOLDAKİ IŞIKLAR": "olcu",
    "KALBİN ZÜMRÜT TEPELERİ": "kalbin-zumrut-tepeleri",
    "KALBİN ZÜMRÜT TEPELERİNDE": "kalbin-zumrut-tepeleri",
}


@dataclass
class Article:
    id: int
    title: str
    issue: int
    page: int | None
    html: str
    audio: str | None
    category_id: int | None = None
    category_name: str | None = None  # used when the CD category is missing and the EPUB names one
    section: str | None = None
    author: str | None = None  # display name; None = unknown
    author_title: str | None = None
    byline: str | None = None  # what the magazine printed, when it differs from author
    glosses: dict[str, str] = field(default_factory=dict)
    first_published_in: int | None = None
    republished_in: list[int] = field(default_factory=list)
    epub_file: str | None = None
    text_root: Path | None = None  # where the images of an article added from print are
    sources: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


# Academic and professional titles written after a name without the usual comma ("Suat Yıldırım Doç. Dr.").
_TRAILING_TITLE = re.compile(
    r"^(?P<name>.*?[^\W\d_]{2,}\.?)\s+(?P<title>(?:(?:Prof|Doç|Y\.\s?Doç|Dr|Op|Uzm|Stj|Yük|Müh|İnş|Yrd)\.\s*)+)$"
)


def split_trailing_title(name: str) -> tuple[str, str]:
    """ "Suat Yıldırım Doç. Dr." → ("Suat Yıldırım", "Doç. Dr."); other names → (name, "")."""
    m = _TRAILING_TITLE.match(name)
    return (m["name"], m["title"].strip()) if m else (name, "")


def split_cd_author(raw: str | None) -> tuple[str | None, str | None]:
    """ "Arif Sarsılmaz, Prof.Dr." → ("Arif Sarsılmaz", "Prof.Dr."); "SIZINTI" → ("Sızıntı", None).

    Also "Suat Yıldırım Doç. Dr." (no comma) → ("Suat Yıldırım", "Doç. Dr."): decision H in
    notes/title-typos-1979-1999.md.
    """
    if not raw or not raw.strip():
        return None, None
    name, _, title = raw.strip().partition(",")
    name = name.strip()
    if not title:
        name, title = split_trailing_title(name)
    if not any(c.isalpha() for c in name):  # author ID 0 on every CD is "."
        return None, None
    if name.upper() == "SIZINTI":
        name = HOUSE
    return name, (title.strip() or None)


_MONTH = "|".join(AYLAR)


def parse_notes(notes: tuple[str, ...]) -> tuple[int | None, list[int]]:
    """EPUB header notes → (first published in issue, [republished in issues])."""
    first, again = None, []
    for n in notes:
        if m := re.search(r"ilk olarak .*?(\d+)\. sayıda", n):
            first = int(m[1])
        elif "yeniden yayımlandı" in n:
            for mon, year in re.findall(rf"({_MONTH}) (\d{{4}})", n):
                again.append(issue_number(int(year), AYLAR.index(mon) + 1))
    return first, again


def match_epub(cd_titles: dict[int, str], epub: list[EpubArticle]) -> dict[int, EpubArticle]:
    """Match CD article IDs to EPUB articles of the same issue by their original titles."""
    by_key: dict[str, EpubArticle] = {}
    for e in epub:
        by_key.setdefault(match_key(e.title), e)
    return {aid: by_key[k] for aid, t in cd_titles.items() if (k := match_key(t)) in by_key}


def merge(
    a: CdArticle,
    authors: dict[int, str],
    categories: dict[int, CdCategory],
    e: EpubArticle | None,
) -> Article:
    out = Article(id=a.id, title=a.title, issue=a.issue, page=a.page, html=a.html, audio=a.audio)
    src = out.sources

    # Category: the CD's, or the EPUB label when the CD points at a missing category.
    if a.category_id in categories:
        out.category_id, src["category"] = a.category_id, "cd"
    elif e and e.label:
        out.category_name, src["category"] = e.label, "epub"
        out.warnings.append(f"category ID {a.category_id} missing on CD; EPUB says {e.label!r}")
    else:
        out.warnings.append(f"category ID {a.category_id} missing on CD and in the EPUB")

    # Section: from the CD category when it is a section, else the EPUB label.
    if a.category_id in SECTION_BY_CATEGORY:
        out.section, src["section"] = SECTION_BY_CATEGORY[a.category_id], "cd"
    elif e and e.label in SECTION_BY_LABEL:
        out.section, src["section"] = SECTION_BY_LABEL[e.label], "epub"

    # Author: the CD's, unless it is missing or the house byline and the EPUB names someone.
    cd_name, cd_title = split_cd_author(authors.get(a.author_id))
    ep_name, ep_title = (e.author, e.author_title) if e else (None, None)
    if ep_name and not ep_title:  # the EPUB writes "Suat Yıldırım Doç. Dr." as one name too
        ep_name, ep_title = split_trailing_title(ep_name)
        ep_title = ep_title or None
    if cd_name is None and ep_name:
        out.author, out.author_title, src["author"] = ep_name, ep_title, "epub"
    elif cd_name == HOUSE and ep_name and ep_name != HOUSE:
        out.author, out.author_title, out.byline, src["author"] = ep_name, ep_title, HOUSE, "epub"
    elif cd_name:
        out.author, out.author_title, src["author"] = cd_name, cd_title, "cd"
        if ep_name and match_key(ep_name) != match_key(cd_name):
            out.warnings.append(f"author differs: CD {cd_name!r}, EPUB {ep_name!r} (kept CD)")
    if out.author is None:
        src["author"] = "none"

    if e:
        out.epub_file = e.file
        out.glosses = dict(e.glosses)
        out.first_published_in, out.republished_in = parse_notes(e.notes)
        if out.glosses:
            src["glosses"] = "epub"
    return out


def epub_id(file: str) -> int:
    """ "yazi_00557.xhtml" → 557: the article's number in its EPUB (unique per EPUB, like CD IDs per CD)."""
    return int(re.search(r"\d+", file)[0])


def epub_article(e: EpubArticle, html: str, issue: int) -> Article:
    """An article of an EPUB-only issue (2004–2016): everything comes from the EPUB; no page number."""
    out = Article(id=epub_id(e.file), title=e.title, issue=issue, page=None, html=html, audio=None)
    src = out.sources
    src["text"] = "epub"
    name, title = e.author, e.author_title
    if name and not title:
        name, split_title = split_trailing_title(name)
        title = split_title or None
    if name and name.upper() == "SIZINTI":
        name = HOUSE
    out.author, out.author_title, src["author"] = name, title, "epub" if name else "none"
    if e.label in SECTION_BY_LABEL:
        out.section, src["section"] = SECTION_BY_LABEL[e.label], "epub"
    if e.label and e.label != "BAŞYAZI":  # Başyazı is a section, not a topic
        out.category_name, src["category"] = e.label, "epub"
    out.epub_file = e.file
    out.glosses = dict(e.glosses)
    if out.glosses:
        src["glosses"] = "epub"
    out.first_published_in, out.republished_in = parse_notes(e.notes)
    return out
