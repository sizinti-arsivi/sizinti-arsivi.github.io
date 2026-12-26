"""Read one extracted EPUB (epub-YYYY-YYYY): issues from toc.ncx, article metadata from each XHTML.

The EPUBs were generated from a website built on the same CD databases. For 1979–2003 their text equals
the CDs'; what they add is metadata: author names, section labels, republication notes, gloss markers.
"""

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from bs4 import BeautifulSoup, Comment, Tag

NCX = {"n": "http://www.daisy.org/z3986/2005/ncx/"}


@dataclass(frozen=True)
class EpubArticle:
    file: str
    title: str
    author: str | None  # None when the EPUB names no author
    author_title: str | None  # academic title, e.g. "Prof.Dr."
    label: str | None  # section or category, e.g. "BAŞYAZI", "Tıp"
    notes: tuple[str, ...] = ()
    glosses: dict[str, str] = field(default_factory=dict)  # word as written → gloss key


def parse_header(p: Tag | None) -> tuple[str | None, str | None, str | None]:
    """The EPUB header line → (author, author_title, label).

    Its structure tells the parts apart: the leading text is the author, a muted span with text after its
    "·" is the academic title, and the text after a bare "·" span is the section or category:
        Arif Sarsılmaz<span> · Prof.Dr.</span><span> · </span>Biyoteknoloji
    Some lines lack parts ("Nurdan Pakdemirli" alone is an author; "<span> · </span>Edebiyat" has no author).
    """
    if p is None:
        return None, None, None
    author = title = label = None
    after_dot = False
    for node in p.children:
        if isinstance(node, Comment):
            continue
        if isinstance(node, Tag):
            text = re.sub(r"\s+", " ", node.get_text()).strip().lstrip("·").strip()
            if text:
                title = text
            after_dot = not text
        elif str(node).strip():
            text = re.sub(r"\s+", " ", str(node)).strip()
            if after_dot:
                label = text
            elif author is None:
                author = text
    return author, title, label


class Epub:
    def __init__(self, root: Path):
        self.root = Path(root) / "EPUB"

    @cached_property
    def issues(self) -> dict[str, list[tuple[str, str]]]:
        """Issue label ("Ocak 2000") → [(article title, file)] in EPUB order."""
        tree = ET.parse(self.root / "toc.ncx")
        out = {}
        for sep in tree.getroot().find("n:navMap", NCX).findall("n:navPoint", NCX):
            label = sep.find("n:navLabel/n:text", NCX).text.strip()
            out[label] = [
                (p.find("n:navLabel/n:text", NCX).text.strip(), p.find("n:content", NCX).get("src"))
                for p in sep.findall("n:navPoint", NCX)
            ]
        return out

    def article(self, file: str) -> EpubArticle:
        soup = BeautifulSoup((self.root / file).read_text(encoding="utf-8"), "html.parser")
        h1 = soup.find("h1")
        header = soup.find("header")
        ps = header.find_all("p") if header else []
        author, author_title, label = parse_header(ps[0] if ps else None)
        notes = tuple(re.sub(r"\s+", " ", p.get_text(" ")).strip() for p in ps[1:])
        body = soup.find(id="article-body")
        glosses = {}
        if body:
            for s in body.find_all("span", class_="gloss"):
                glosses.setdefault(s.get_text().strip(), s.get("data-gloss", ""))
        return EpubArticle(
            file=file,
            title=h1.get_text().strip() if h1 else "",
            author=author,
            author_title=author_title,
            label=label,
            notes=notes,
            glosses=dict(sorted(glosses.items())),
        )

    def body_html(self, file: str) -> str:
        """The article text as HTML (inside #article-body), for when the CD holds the wrong text."""
        soup = BeautifulSoup((self.root / file).read_text(encoding="utf-8"), "html.parser")
        body = soup.find(id="article-body")
        if not body:
            return ""
        for img in body.find_all("img", recursive=False):  # images sit between paragraphs: give each its own
            img.wrap(soup.new_tag("p"))
        return body.decode_contents()

    def articles_for(self, label: str) -> list[EpubArticle]:
        return [self.article(f) for _, f in self.issues.get(label, [])]
