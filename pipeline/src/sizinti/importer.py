"""Import one issue: sources → content/issues/<n>/, content/images/<n>/, shared indexes, report."""

import json
import re
import shutil
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

import yaml

from .cd import Cd
from .epub import Epub
from .fixes import Change, Fixes, normalize_title
from .images import IssueImages
from .issues import cd_folder, epub_folder, issue
from .markdown import html_to_markdown
from .merge import Article, match_epub, merge
from .pages import format_pages, page_ends
from .slugs import slugify, unique

UNKNOWN = "bilinmiyor"
LAST_VOLUME = 38  # cilt 38 = Feb 2016 – Jun 2016, the last issues


@dataclass
class ImportResult:
    issue: int
    articles: list[Article]
    slugs: dict[int, str]
    changes: list[Change]
    images: IssueImages
    unmatched_epub: list[str] = field(default_factory=list)
    warnings: dict[int, list[str]] = field(default_factory=dict)
    page_ends: dict[int, int | None] = field(default_factory=dict)


def _dump_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


# Sources are read once per run and shared by all issues imported in it.
@cache
def _cd(path: Path) -> Cd:
    return Cd(path)


@cache
def _epub(path: Path) -> Epub:
    return Epub(path)


@cache
def _fixes(path: Path) -> Fixes:
    return Fixes(path)


def import_issue(number: int, sources: Path, content: Path, fixes_path: Path) -> ImportResult:
    iss = issue(number)
    cd_dir = cd_folder(sources, iss.volume)
    if cd_dir is None:
        raise SystemExit(f"No CD for cilt {iss.volume}; EPUB-only import is not implemented yet.")
    ep_dir = epub_folder(sources, iss.year)
    cd, fixes = _cd(cd_dir), _fixes(fixes_path)

    raw_titles = {a.id: a.title for a in cd.articles}  # the EPUB keeps the CD's original titles
    fixed, changes = fixes.apply_articles(cd_dir.name, cd.articles)
    categories, cat_changes = fixes.apply_categories(cd_dir.name, cd.categories)
    in_issue = [a for a in fixed if a.issue == number]

    epub_articles = _epub(ep_dir).articles_for(iss.label) if ep_dir else []
    matched = match_epub({a.id: raw_titles[a.id] for a in in_issue}, epub_articles)
    articles = [merge(a, cd.authors, categories, matched.get(a.id)) for a in in_issue]
    for a in articles:
        if o := fixes.author_override(cd_dir.name, a.id):
            changes.append(
                Change(cd_dir.name, f"article {a.id}", "author", a.author, o["author"], o["reason"])
            )
            a.author, a.byline, a.author_title, a.sources["author"] = o["author"], o["byline"], None, "fixes"
    supplied: dict[int, list[str]] = {}  # print checks the pipeline adds itself
    for a in articles:
        fix, rec = fixes.article_fix(cd_dir.name, a.id), f"article {a.id}"
        if "section" in fix and fix["section"] != a.section:
            changes.append(Change(cd_dir.name, rec, "section", a.section, fix["section"], fix["reason"]))
            a.section, a.sources["section"] = fix["section"], "fixes"
        if not a.title.strip():
            cat = categories[a.category_id].name if a.category_id in categories else a.category_name
            if cat:
                title, _ = fixes.style_title(normalize_title(cat))
                reason = "Untitled in the sources: named after its category, as the EPUB does (decision D)"
                changes.append(Change(cd_dir.name, rec, "title", "", title, reason))
                a.title = title
                supplied[a.id] = [
                    f"no title in the sources, named after its category ({title}): check the printed title"
                ]
    articles.sort(key=lambda a: (a.page is None, a.page or 0, a.id))
    ends = dict(zip([a.id for a in articles], page_ends([a.page for a in articles]), strict=True))

    taken: set[str] = set()
    slugs = {}
    for a in articles:
        slugs[a.id] = unique(slugify(a.title) or str(a.id), taken)
        taken.add(slugs[a.id])

    # Regenerate this issue from scratch so no stale files remain.
    issue_dir, image_dir = content / "issues" / str(number), content / "images" / str(number)
    for d in (issue_dir, image_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    images = IssueImages(cd, image_dir)

    cd_issue = cd.issues.get(number)
    covers = {
        "front": images.cover(cd_issue.cover_front if cd_issue else None, "front"),
        "back": images.cover(cd_issue.cover_back if cd_issue else None, "back"),
    }

    warnings: dict[int, list[str]] = {}
    category_slugs: dict[str, dict] = {}

    def category_entry(a: Article) -> str | None:
        if a.category_id in categories:
            c = categories[a.category_id]
            slug = slugify(c.name)
            parent = categories.get(c.parent_id) if c.parent_id else None
            category_slugs[slug] = {"name": c.name, "parent": slugify(parent.name) if parent else None}
            if parent:
                category_slugs.setdefault(slugify(parent.name), {"name": parent.name, "parent": None})
            return slug
        if a.category_name:
            slug = slugify(a.category_name)
            category_slugs.setdefault(slug, {"name": a.category_name, "parent": None})
            return slug
        return None

    authors: dict[str, dict] = {}
    for a in articles:
        slug = slugs[a.id]
        fix, rec = fixes.article_fix(cd_dir.name, a.id), f"article {a.id}"
        html, resolver, text_missing = a.html, images.resolver(slug), None
        if fix.get("text") == "missing":
            html, text_missing = "", fix["reason"]
            changes.append(
                Change(cd_dir.name, rec, "text", "text of another article", "missing", fix["reason"])
            )
        elif fix.get("text") == "epub" and a.epub_file and ep_dir:
            ep = _epub(ep_dir)
            html, resolver, a.sources["text"] = (
                ep.body_html(a.epub_file),
                images.resolver(slug, ep.root),
                "epub",
            )
            changes.append(Change(cd_dir.name, rec, "text", "CD", f"EPUB {a.epub_file}", fix["reason"]))
        elif fix.get("text"):
            a.warnings.append(f"fixes.yaml asks for text {fix['text']!r}, but it is not available")
        result = html_to_markdown(html, resolver)
        warnings[a.id] = a.warnings + result.warnings
        author_slug = slugify(a.author) if a.author else UNKNOWN
        authors[author_slug] = {"name": a.author or "Yazarı bilinmiyor"}
        front = {
            "id": a.id,
            "source": cd_dir.name,
            "title": a.title,
            "slug": slug,
            "issue": number,
            "volume": iss.volume,
            "year": iss.year,
            "month": iss.month,
            "page": a.page,
            "page_end": ends[a.id],
            "section": a.section,
            "category": category_entry(a),
            "author": author_slug,
            "author_title": a.author_title,
            "byline": a.byline,
            "images": [r.name for r in images.renames if r.article == slug],
            "glosses": a.glosses,
            "first_published_in": a.first_published_in,
            "republished_in": a.republished_in,
            "audio": None,
            "text_missing": text_missing,  # why the text is missing, when the sources hold another article's
            "to_check": fixes.checks(cd_dir.name, a.id) + supplied.get(a.id, []),  # against the printed issue
            "sources": a.sources,
        }
        fm = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=1000)
        (issue_dir / f"{slug}.md").write_text(f"---\n{fm}---\n\n{result.markdown}", encoding="utf-8")

    olcu = next((slugs[a.id] for a in articles if a.section == "olcu"), None)
    _dump_json(
        issue_dir / "issue.json",
        {
            "number": number,
            "volume": iss.volume,
            "year": iss.year,
            "month": iss.month,
            "label": iss.label,
            "covers": covers,
            "articles": [slugs[a.id] for a in articles if slugs[a.id] != olcu],
            "olcu": olcu,
            "sources": {"cd": cd_dir.name, "epub": ep_dir.name if ep_dir else None},
        },
    )

    _update_indexes(content, authors, category_slugs)

    used = {f"article {a.id}" for a in articles}
    used_cats = {f"category {a.category_id}" for a in articles}
    relevant = [c for c in changes if c.record in used] + [c for c in cat_changes if c.record in used_cats]
    unmatched = [e.title for e in epub_articles if e not in matched.values()]
    result = ImportResult(number, articles, slugs, relevant, images, unmatched, warnings, ends)
    _write_report(content / "reports" / f"{number}.md", result, cd_dir.name, ep_dir.name if ep_dir else None)
    return result


_AUTHOR_LINE = re.compile(r"^author: *(.*)$", re.M)


def prune_authors(content: Path) -> list[str]:
    """Drop authors no article uses any more (a fix or a source change removed them). Run after a batch."""
    used = set()
    for md in (content / "issues").glob("*/*.md"):
        head = md.read_text(encoding="utf-8").split("\n---", 1)[0]
        if m := _AUTHOR_LINE.search(head):
            used.add(m[1].strip().strip("'\""))
    a = _load_json(content / "authors.json")
    dropped = sorted(k for k in a if k not in used)
    if dropped:
        _dump_json(content / "authors.json", {k: v for k, v in a.items() if k in used})
    return dropped


def _update_indexes(content: Path, authors: dict, categories: dict) -> None:
    a = _load_json(content / "authors.json")
    a.update(authors)
    _dump_json(content / "authors.json", dict(sorted(a.items())))
    c = _load_json(content / "categories.json")
    for k, v in categories.items():
        if k not in c or v.get("parent"):
            c[k] = v
    _dump_json(content / "categories.json", dict(sorted(c.items())))

    imported = {int(p.name) for p in (content / "issues").iterdir() if p.is_dir() and p.name.isdigit()}
    volumes = {}
    for vol in range(1, LAST_VOLUME + 1):
        numbers = range((vol - 1) * 12 + 1, min(vol * 12, 449) + 1)
        volumes[str(vol)] = {
            "volume": vol,
            "issues": [{"number": n, "label": issue(n).label, "imported": n in imported} for n in numbers],
        }
    _dump_json(content / "volumes.json", volumes)


def _write_report(path: Path, r: ImportResult, cd_name: str, epub_name: str | None) -> None:
    iss = issue(r.issue)
    L = [f"# Import report: issue {r.issue} ({iss.label}, cilt {iss.volume})", ""]
    L.append(f"Sources: `{cd_name}`, `{epub_name or 'no EPUB'}`. Articles: {len(r.articles)}.")
    L += ["", "## Articles", "", "| Page | Title | Author | Section | Sources |", "|---|---|---|---|---|"]
    for a in r.articles:
        who = a.author or "bilinmiyor"
        if a.byline:
            who += f" (printed: {a.byline})"
        srcs = ", ".join(f"{k}: {v}" for k, v in sorted(a.sources.items()))
        pages = format_pages(a.page, r.page_ends.get(a.id)) or "–"
        L.append(f"| {pages} | {a.title} | {who} | {a.section or ''} | {srcs} |")
    L += ["", "## Fixes applied", ""]
    if r.changes:
        L += ["| Record | Field | Old | New | Reason |", "|---|---|---|---|---|"]
        L += [f"| {c.record} | {c.field} | {c.old} | {c.new} | {c.reason} |" for c in r.changes]
    else:
        L.append("None.")
    L += ["", "## Images", "", "| For | Original | New | Size |", "|---|---|---|---|"]
    L += [f"| {x.article} | `{x.original}` | `{x.name}` | {x.width}×{x.height} |" for x in r.images.renames]
    L += ["", "## Warnings", ""]
    warn = [(a, w) for a in r.articles for w in r.warnings.get(a.id, [])]
    L += [f"- {r.slugs[a.id]}: {w}" for a, w in warn] or ["None."]
    if r.unmatched_epub:
        L += ["", "## EPUB articles without a CD match", ""] + [f"- {t}" for t in r.unmatched_epub]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
