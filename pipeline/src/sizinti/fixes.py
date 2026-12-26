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
    return re.sub(r"\s+", " ", title).strip()


class Fixes:
    def __init__(self, path: Path):
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        self.title_variants: dict[str, str] = data.get("title_variants") or {}
        self.cds: dict[str, dict] = data.get("cds") or {}
        self.categories: dict = data.get("categories") or {}

    def _cd(self, source: str) -> dict:
        return self.cds.get(source) or {}

    def apply_articles(self, source: str, articles: list[CdArticle]) -> tuple[list[CdArticle], list[Change]]:
        per_id = {int(k): v for k, v in (self._cd(source).get("articles") or {}).items()}
        out, changes = [], []
        for a in articles:
            rec = f"article {a.id}"
            fix = per_id.get(a.id, {})
            if fix.get("drop"):
                changes.append(Change(source, rec, "dropped", a.title.strip(), None, fix["reason"]))
                continue
            title = normalize_title(a.title)
            if title in self.title_variants:
                new = self.title_variants[title]
                changes.append(Change(source, rec, "title", title, new, "Title variant (title_variants)"))
                title = new
            if "title" in fix and fix["title"] != title:
                changes.append(Change(source, rec, "title", title, fix["title"], fix["reason"]))
                title = fix["title"]
            issue = a.issue
            if "issue" in fix and fix["issue"] != issue:
                changes.append(Change(source, rec, "issue", issue, fix["issue"], fix["reason"]))
                issue = fix["issue"]
            out.append(replace(a, title=title, issue=issue))
        return out, changes

    def author_override(self, source: str, article_id: int) -> dict | None:
        """{"author", "byline", "reason"} when fixes.yaml sets the author of an article."""
        fix = (self._cd(source).get("articles") or {}).get(article_id) or {}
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
