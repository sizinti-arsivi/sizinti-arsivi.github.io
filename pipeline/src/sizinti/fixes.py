"""Apply the metadata corrections in pipeline/fixes.yaml. Article text is never changed."""

import re
from dataclasses import dataclass, replace
from pathlib import Path

import yaml

from .cd import CdArticle, CdCategory

KONULAR = 5  # category ID of the KONULAR section


@dataclass(frozen=True)
class Change:
    """One correction, for the pipeline report."""

    source: str
    record: str  # e.g. "article 5368", "category 44"
    field: str
    old: object
    new: object
    reason: str


def normalize_title(title: str) -> str:
    """Collapse runs of spaces and drop invisible soft hyphens, as article text does."""
    return re.sub(r"\s+", " ", title.replace("\xad", "")).strip()


def lowercase_ve(title: str) -> str:
    """ "Vagon Ve Lokomotif" → "Vagon ve Lokomotif". ALL-CAPS titles are kept as printed."""
    if title.upper() == title:
        return title
    return re.sub(r"(?<=\S )(Ve|VE|Veya|VEYA)(?= \S)", lambda m: m[1].lower(), title)


def colon_spacing(title: str) -> str:
    """ "Kudret Mucizesi : Ağız Sütü", "Alternatif Bitki:Bambu" → "word: Word"; "10:30" stays."""
    title = re.sub(r"\s*:(?:\s*:)*", ":", title)  # "Ümit ::Peptitler" has two
    return re.sub(r":(?=[^\s\d])", ": ", title)


def series_number(title: str) -> str:
    """ "Vücud-2", "Meçhul-40 (Pankreas…)", "(… Diyor–19)" → "Vücud - 2", "Meçhul - 40 (…)", "(… Diyor - 19)".

    A number after another number is a range ("1914-1918"), not a series number.
    """
    title = re.sub(r"([-–]\s?\d+)\(", r"\1 (", title)  # "Kâinat-1(Tesadüf…)" lacks the space
    return re.sub(r"(?<=[^\s\d])\s?[-–]\s?(\d+)(?=\)?$|\s*\([^()]*\)$|\s*:)", r" - \1", title)


TITLE_RULES = {"lowercase_ve": lowercase_ve, "colon_spacing": colon_spacing, "series_number": series_number}


class Fixes:
    def __init__(self, path: Path):
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        self.title_variants: dict[str, str] = data.get("title_variants") or {}
        self.cds: dict[str, dict] = data.get("cds") or {}
        self.epubs: dict[str, dict] = data.get("epubs") or {}  # corrections to EPUB-only issues (2004–2016)
        self.categories: dict = data.get("categories") or {}
        self.title_rules: dict[str, dict] = data.get("title_rules") or {}
        unknown = set(self.title_rules) - set(TITLE_RULES)
        if unknown:
            raise ValueError(f"fixes.yaml: unknown title rules {sorted(unknown)}")

    def style_title(self, title: str) -> tuple[str, list[str]]:
        """Apply the title rules switched on in fixes.yaml; returns the title and the reasons that applied."""
        reasons = []
        for name, rule in self.title_rules.items():
            new = TITLE_RULES[name](title)
            if new != title:
                title = new
                reasons.append(rule["reason"])
        return title, reasons

    def article_fix(self, source: str, article_id: int) -> dict:
        """The fixes.yaml entry of one article ({} when there is none)."""
        return (self._cd(source).get("articles") or {}).get(article_id) or {}

    def checks(self, source: str, article_id: int) -> list[str]:
        """What to check against the printed issue for this article ("check" in fixes.yaml)."""
        check = self.article_fix(source, article_id).get("check")
        return [check] if isinstance(check, str) else list(check or [])

    def _cd(self, source: str) -> dict:
        return self.cds.get(source) or self.epubs.get(source) or {}

    def fix_title(self, source: str, article_id: int, title: str) -> tuple[str, list[Change]]:
        """Trim, then title_variants, the article's own title fix, and the title rules, in that order."""
        rec, fix, changes = f"article {article_id}", self.article_fix(source, article_id), []
        title = normalize_title(title)
        if title in self.title_variants:
            new = self.title_variants[title]
            changes.append(Change(source, rec, "title", title, new, "Title variant (title_variants)"))
            title = new
        if "title" in fix and fix["title"] != title:
            changes.append(Change(source, rec, "title", title, fix["title"], fix["reason"]))
            title = fix["title"]
        styled, reasons = self.style_title(title)
        if reasons:
            changes.append(Change(source, rec, "title", title, styled, "; ".join(reasons)))
            title = styled
        return title, changes

    def apply_articles(self, source: str, articles: list[CdArticle]) -> tuple[list[CdArticle], list[Change]]:
        per_id = {int(k): v for k, v in (self._cd(source).get("articles") or {}).items()}
        out, changes = [], []
        for a in articles:
            rec = f"article {a.id}"
            fix = per_id.get(a.id, {})
            if fix.get("drop"):
                changes.append(Change(source, rec, "dropped", a.title.strip(), None, fix["reason"]))
                continue
            title, title_changes = self.fix_title(source, a.id, a.title)
            changes += title_changes
            issue = a.issue
            if "issue" in fix and fix["issue"] != issue:
                changes.append(Change(source, rec, "issue", issue, fix["issue"], fix["reason"]))
                issue = fix["issue"]
            category_id = a.category_id
            if "category" in fix and fix["category"] != category_id:
                changes.append(Change(source, rec, "category", category_id, fix["category"], fix["reason"]))
                category_id = fix["category"]
            out.append(replace(a, title=title, issue=issue, category_id=category_id))
        return out, changes

    def author_override(self, source: str, article_id: int) -> dict | None:
        """{"author", "byline", "reason"} when fixes.yaml sets the author of an article."""
        fix = self.article_fix(source, article_id)
        if "author" not in fix:
            return None
        return {"author": fix["author"], "byline": fix.get("byline"), "reason": fix["reason"]}

    def apply_categories(
        self, source: str, categories: dict[int, CdCategory]
    ) -> tuple[dict[int, CdCategory], list[Change]]:
        move = (self._cd(source).get("categories") or {}).get("move_under_konular") or (
            self.categories.get("move_under_konular") or {}
        )
        ids, reason = set(move.get("ids") or []), move.get("reason", "")
        out, changes = {}, []
        for cid, c in categories.items():
            if cid in ids and c.parent_id != KONULAR:
                changes.append(Change(source, f"category {cid}", "parent", c.parent_id, KONULAR, reason))
                c = replace(c, parent_id=KONULAR)
            out[cid] = c
        return out, changes
