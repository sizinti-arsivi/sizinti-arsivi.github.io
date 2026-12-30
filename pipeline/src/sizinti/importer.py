"""Import one issue: sources → content/issues/<n>/, content/images/<n>/, shared indexes, report."""

import csv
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
from .issues import cd_folder, cover_folder, epub_folder, issue
from .markdown import html_to_markdown
from .merge import Article, epub_article, epub_id, match_epub, merge
from .pages import format_pages, page_ends
from .slugs import slugify, unique

UNKNOWN = "bilinmiyor"
# EPUB section labels whose category on the CDs has another name
LABEL_CATEGORY = {"KALBİN ZÜMRÜT TEPELERİ": "kalbin-zumrut-tepelerinde"}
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


@dataclass
class Gathered:
    """One issue's articles from its sources, corrected and in printed order, ready to be written."""

    source: str  # the CD (or, for 2004–2016, the EPUB) folder: key in fixes.yaml, "source" in front matter
    articles: list[Article]
    changes: list[Change]
    cd: Cd | None = None
    cd_name: str | None = None
    epub_dir: Path | None = None
    categories: dict = field(default_factory=dict)  # CD category ID → CdCategory
    covers: tuple[Path | None, Path | None] = (None, None)
    cover_notes: tuple[str | None, str | None] = (None, None)  # what is weak: images.py, cover()
    text_root: Path | None = None  # where image paths in the article text resolve (the EPUB, when EPUB-only)
    supplied: dict[int, list[str]] = field(default_factory=dict)  # print checks the pipeline adds itself
    unmatched: list[str] = field(default_factory=list)  # EPUB articles without a CD match
    pdf: dict | None = None  # the printed issue as a PDF (sources/printed-pdfs.csv)
    recordings: dict = field(default_factory=dict)  # (issue, article ID) → recording (sources/audio.csv)
    printed: dict = field(default_factory=dict)  # what the printed issue says (`printed` in fixes.yaml)


@cache
def _printed_pdfs(path: Path) -> dict[int, dict]:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return {
            int(r["issue"]): {"file": r["file"], "bytes": int(r["bytes"]), "pages": int(r["pages"])}
            for r in csv.DictReader(f)
        }


@cache
def _recordings(path: Path) -> dict[tuple[int, int], dict]:
    """Recordings listed by sources/make_audio.py: (issue, article ID) → a file at /ses-N/, or a link."""
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return {(int(r["issue"]), int(r["id"])): _recording(r) for r in csv.DictReader(f)}


def _recording(r: dict) -> dict:
    where = {"link": r["link"]} if r["link"] else {"file": r["file"], "bytes": int(r["bytes"])}
    part = {"part": r["part"]} if r["part"] else {}
    return where | {"seconds": int(r["seconds"])} | part


def import_issue(number: int, sources: Path, content: Path, fixes_path: Path, lists: Path) -> ImportResult:
    """`sources`: the extracted CDs and EPUBs. `lists`: the repository's sources/ folder."""
    iss, fixes = issue(number), _fixes(fixes_path)
    cd_dir, ep_dir = cd_folder(sources, iss.volume), epub_folder(sources, iss.year)
    if cd_dir:
        g = _gather_cd(number, cd_dir, ep_dir, fixes)
    elif ep_dir:
        g = _gather_epub(number, ep_dir, fixes, lists)
        g.covers, g.cover_notes = _epub_covers(number, sources, lists)
    else:
        raise SystemExit(f"No source covers issue {number}.")
    g.pdf = _printed_pdfs(lists / "printed-pdfs.csv").get(number)
    g.recordings = _recordings(lists / "audio.csv")
    return _write_issue(number, g, content, fixes)


def _gather_cd(number: int, cd_dir: Path, ep_dir: Path | None, fixes: Fixes) -> Gathered:
    """1979–2003: the CD is primary (text, pages, images, covers); the EPUB adds authors, sections."""
    iss, cd = issue(number), _cd(cd_dir)
    raw_titles = {a.id: a.title for a in cd.articles}  # the EPUB keeps the CD's original titles
    fixed, changes = fixes.apply_articles(cd_dir.name, cd.articles)
    categories, cat_changes = fixes.apply_categories(cd_dir.name, cd.categories)
    in_issue = [a for a in fixed if a.issue == number]

    epub_articles = _epub(ep_dir).articles_for(iss.label) if ep_dir else []
    matched = match_epub({a.id: raw_titles[a.id] for a in in_issue}, epub_articles)
    articles = [merge(a, cd.authors, categories, matched.get(a.id)) for a in in_issue]
    g = Gathered(
        cd_dir.name, articles, changes, cd=cd, cd_name=cd_dir.name, epub_dir=ep_dir, categories=categories
    )
    _apply_article_fixes(g, fixes)
    articles.sort(key=lambda a: (a.page is None, a.page or 0, a.id))
    cd_issue = cd.issues.get(number)
    g.covers = (cd_issue.cover_front, cd_issue.cover_back) if cd_issue else (None, None)
    used_cats = {f"category {a.category_id}" for a in articles}
    g.changes += [c for c in cat_changes if c.record in used_cats]
    g.unmatched = [e.title for e in epub_articles if e not in matched.values()]
    return g


def _gather_epub(number: int, ep_dir: Path, fixes: Fixes, lists: Path) -> Gathered:
    """2004–2016: the EPUB is the only source. No page numbers or covers; its order is the printed order.

    Page numbers, and the order they give, come from the printed issue where we have it (`printed`).
    """
    iss, ep = issue(number), _epub(ep_dir)
    articles, changes = [], []
    in_issue = ep.articles_for(iss.label)
    for e in in_issue:
        a = epub_article(e, ep.body_html(e.file), number)
        if (other := fixes.article_fix(ep_dir.name, a.id).get("text_from")) is not None:
            twin = next(x for x in in_issue if epub_id(x.file) == other)
            a.html, a.glosses = ep.body_html(twin.file), dict(twin.glosses)
            rec, reason = f"article {a.id}", fixes.article_fix(ep_dir.name, a.id)["reason"]
            changes.append(Change(ep_dir.name, rec, "text", "empty", f"article {other}", reason))
        if fix := fixes.article_fix(ep_dir.name, a.id):
            if fix.get("drop"):
                changes.append(
                    Change(ep_dir.name, f"article {a.id}", "dropped", a.title, None, fix["reason"])
                )
                continue
        a.title, title_changes = fixes.fix_title(ep_dir.name, a.id, a.title)
        changes += title_changes
        articles.append(a)
    g = Gathered(ep_dir.name, articles, changes, epub_dir=ep_dir, text_root=ep.root)
    g.printed = fixes.printed.get(number) or {}
    _add_printed_articles(g, number, lists / "printed-articles")
    _apply_article_fixes(g, fixes)
    _apply_printed(g, number)
    return g


def _add_printed_articles(g: Gathered, number: int, folder: Path) -> None:
    """Articles the EPUB lacks, with their text taken from the issue's PDF (`added` in a `printed` block)."""
    for x in g.printed.get("added") or []:
        html = (folder / x["text"]).read_text(encoding="utf-8")
        a = Article(x["id"], x["title"], number, x["page"], html, None, text_root=folder)
        a.category_name, a.author, a.author_title = x["category"], x["author"], x.get("author_title")
        a.sources = dict.fromkeys(("text", "page", "title", "author"), "print") | {"category": "fixes"}
        g.articles.append(a)
        reason = g.printed["from"]
        g.changes.append(Change(g.source, f"article {a.id}", "added", None, x["title"], reason))


PRINTED_FIELDS = ("page", "title", "author", "author_title", "byline")


def _apply_printed(g: Gathered, number: int) -> None:
    """Corrections read in the printed issue: page numbers (and the order), titles, authors, bylines."""
    entries, reason = g.printed.get("articles") or {}, g.printed.get("from")
    if unknown := set(entries) - {a.id for a in g.articles}:
        raise ValueError(f"fixes.yaml: printed {number} names articles the issue lacks: {sorted(unknown)}")
    for a in g.articles:
        entry = entries.get(a.id) or {}
        for name in PRINTED_FIELDS:
            if name in entry and entry[name] != getattr(a, name):
                old = getattr(a, name)
                g.changes.append(Change(g.source, f"article {a.id}", name, old, entry[name], reason))
                setattr(a, name, entry[name])
                a.sources["author" if name in ("author_title", "byline") else name] = "print"
    if all(a.page for a in g.articles):
        g.articles.sort(key=lambda a: a.page)


def _page_ends(g: Gathered) -> dict[int, int | None]:
    """Last page of each article: as read in print, else the page before the next article or section.

    A box on another article's page fills that page only and ends nothing.
    """
    entries = g.printed.get("articles") or {}
    boxes = {a.id: a.page for a in g.articles if (entries.get(a.id) or {}).get("box")}
    rest = [a for a in g.articles if a.id not in boxes]
    others = [m["page"] for m in g.printed.get("missing") or [] if not m.get("box")]
    ends = dict(zip([a.id for a in rest], page_ends([a.page for a in rest], others), strict=True))
    read = {i: entry["page_end"] for i, entry in entries.items() if "page_end" in entry}
    return boxes | ends | read


@cache
def _cover_index(folder: Path) -> dict[int, dict]:
    with open(folder / "index.csv", encoding="utf-8") as f:
        return {int(r["issue"]): r for r in csv.DictReader(f)}


def _recovered_front_cover(number: int, folder: Path | None) -> tuple[tuple, tuple]:
    """Front cover of an EPUB-only issue from the recovered covers (it has no back covers)."""
    path = folder / f"{number}.webp" if folder else None
    if not path or not path.exists():
        return (None, None), (None, None)
    quality = (_cover_index(folder).get(number) or {}).get("quality_note", "")
    note = "thumbnail" if "thumbnail" in quality else "mockup" if "mockup" in quality else None
    return (path, None), (note, None)


def _epub_covers(number: int, sources: Path, lists: Path) -> tuple[tuple, tuple]:
    """Both covers of an EPUB-only issue: from its PDF, else one found on its own, else a recovered front."""
    covers, notes = map(list, _recovered_front_cover(number, cover_folder(sources)))
    found = _found_covers(lists / "covers-found.csv")
    for i, side in enumerate(("front", "back")):
        name = f"{number}-{side}.png"
        if (number, side) in found and (path := sources / "covers-found" / name).exists():
            covers[i], notes[i] = path, found[number, side]
        if (path := sources / "covers-pdf" / name).exists():  # saved by sources/add_pdf.py
            covers[i], notes[i] = path, None
    return tuple(covers), tuple(notes)


@cache
def _found_covers(path: Path) -> dict[tuple[int, str], str | None]:
    """Covers listed by sources/add_cover.py: (issue, side) → what is weak about the image, if anything."""
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return {(int(r["issue"]), r["side"]): r["note"] or None for r in csv.DictReader(f)}


def _apply_article_fixes(g: Gathered, fixes: Fixes) -> None:
    """Author and section overrides from fixes.yaml, and titles for untitled articles."""
    for a in g.articles:
        rec = f"article {a.id}"
        if o := fixes.author_override(g.source, a.id):
            g.changes.append(Change(g.source, rec, "author", a.author, o["author"], o["reason"]))
            a.author, a.byline, a.author_title, a.sources["author"] = o["author"], o["byline"], None, "fixes"
        if a.author:
            name, reason = fixes.fix_author(a.author)
            if reason:
                g.changes.append(Change(g.source, rec, "author", a.author, name, reason))
                a.author = name
        fix = fixes.article_fix(g.source, a.id)
        if "section" in fix and fix["section"] != a.section:
            g.changes.append(Change(g.source, rec, "section", a.section, fix["section"], fix["reason"]))
            a.section, a.sources["section"] = fix["section"], "fixes"
        if not a.title.strip():
            cat = g.categories[a.category_id].name if a.category_id in g.categories else a.category_name
            if cat:
                title, _ = fixes.style_title(normalize_title(cat))
                reason = "Untitled in the sources: named after its category, as the EPUB does (decision D)"
                g.changes.append(Change(g.source, rec, "title", "", title, reason))
                a.title = title
                g.supplied[a.id] = [
                    f"no title in the sources, named after its category ({title}): check the printed title"
                ]


def _write_issue(number: int, g: Gathered, content: Path, fixes: Fixes) -> ImportResult:
    iss, articles = issue(number), g.articles
    ends = _page_ends(g)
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
    images = IssueImages(g.cd, image_dir)
    covers = {
        "front": images.cover(g.covers[0], "front", g.cover_notes[0]),
        "back": images.cover(g.covers[1], "back", g.cover_notes[1]),
    }

    warnings: dict[int, list[str]] = {}
    category_slugs: dict[str, dict] = {}
    known_categories = _load_json(content / "categories.json")

    def category_entry(a: Article) -> str | None:
        if a.category_id in g.categories:
            c = g.categories[a.category_id]
            slug = slugify(c.name)
            parent = g.categories.get(c.parent_id) if c.parent_id else None
            category_slugs[slug] = {"name": c.name, "parent": slugify(parent.name) if parent else None}
            if parent:
                category_slugs.setdefault(slugify(parent.name), {"name": parent.name, "parent": None})
            return slug
        if a.category_name:  # an EPUB label: the CD category of that name, or a new topic under Konular
            slug = LABEL_CATEGORY.get(a.category_name) or slugify(a.category_name)
            entry = known_categories.get(slug) or {"name": a.category_name, "parent": "konular"}
            category_slugs.setdefault(slug, entry)
            return slug
        return None

    authors: dict[str, dict] = {}
    for a in articles:
        slug = slugs[a.id]
        fix, rec = fixes.article_fix(g.source, a.id), f"article {a.id}"
        html, resolver, text_missing = a.html, images.resolver(slug, a.text_root or g.text_root), None
        if fix.get("text") == "missing":
            html, text_missing = "", fix["reason"]
            g.changes.append(
                Change(g.source, rec, "text", "text of another article", "missing", fix["reason"])
            )
        elif fix.get("text") == "epub" and a.epub_file and g.epub_dir and g.cd:
            ep = _epub(g.epub_dir)
            html, resolver, a.sources["text"] = (
                ep.body_html(a.epub_file),
                images.resolver(slug, ep.root),
                "epub",
            )
            g.changes.append(Change(g.source, rec, "text", "CD", f"EPUB {a.epub_file}", fix["reason"]))
        elif fix.get("text"):
            a.warnings.append(f"fixes.yaml asks for text {fix['text']!r}, but it is not available")
        html, repairs = fixes.restore_letters(number, html)
        for n, reason in repairs:
            g.changes.append(Change(g.source, rec, "text", "damaged letters", f"{n} restored", reason))
        result = html_to_markdown(html, resolver)
        warnings[a.id] = a.warnings + result.warnings
        author_slug = slugify(a.author) if a.author else UNKNOWN
        authors[author_slug] = {"name": a.author or "Yazarı bilinmiyor"}
        front = {
            "id": a.id,
            "source": g.source,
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
            "audio": g.recordings.get((number, a.id)),
            "text_missing": text_missing,  # why the text is missing, when the sources hold another article's
            "to_check": fixes.checks(g.source, a.id) + g.supplied.get(a.id, []),  # against the printed issue
            "sources": a.sources,
        }
        fm = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=1000)
        (issue_dir / f"{slug}.md").write_text(f"---\n{fm}---\n\n{result.markdown}", encoding="utf-8")

    olcu = next((slugs[a.id] for a in articles if a.section == "olcu"), None)
    epub_name = g.epub_dir.name if g.epub_dir else None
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
            **({"pdf": g.pdf} if g.pdf else {}),
            **_printed_meta(g.printed),
            "sources": {"cd": g.cd_name, "epub": epub_name},
        },
    )

    _update_indexes(content, authors, category_slugs)

    used = {f"article {a.id}" for a in articles}
    relevant = [c for c in g.changes if c.record in used] + [
        c for c in g.changes if c.record.startswith("category ")
    ]
    result = ImportResult(number, articles, slugs, relevant, images, g.unmatched, warnings, ends)
    _write_report(content / "reports" / f"{number}.md", result, g.cd_name, epub_name)
    return result


def _printed_meta(printed: dict) -> dict:
    """For issue.json: what a look at the printed issue settled, for the to-recover list."""
    if "olcu" not in printed and not printed.get("missing"):
        return {}
    missing = [{"page": m["page"], "title": m["title"]} for m in printed.get("missing") or []]
    return {"printed": {"olcu": printed.get("olcu"), "missing": missing}}


_AUTHOR_LINE = re.compile(r"^author: *(.*)$", re.M)


_CATEGORY_LINE = re.compile(r"^category: *(.*)$", re.M)


def prune_indexes(content: Path) -> list[str]:
    """Drop authors and categories no article uses any more (a fix or a source change removed them).

    Categories stay when an article uses them or a category under them. Run after a batch.
    """
    used_authors, used_categories = set(), set()
    for md in (content / "issues").glob("*/*.md"):
        head = md.read_text(encoding="utf-8").split("\n---", 1)[0]
        if m := _AUTHOR_LINE.search(head):
            used_authors.add(m[1].strip().strip("'\""))
        if (m := _CATEGORY_LINE.search(head)) and m[1].strip() != "null":
            used_categories.add(m[1].strip().strip("'\""))
    dropped = []
    a = _load_json(content / "authors.json")
    if gone := sorted(k for k in a if k not in used_authors):
        _dump_json(content / "authors.json", {k: v for k, v in a.items() if k in used_authors})
        dropped += [f"author {k}" for k in gone]
    c = _load_json(content / "categories.json")
    keep = set(used_categories)
    for slug in used_categories:  # and their parents
        parent = (c.get(slug) or {}).get("parent")
        while parent and parent not in keep:
            keep.add(parent)
            parent = (c.get(parent) or {}).get("parent")
    if gone := sorted(k for k in c if k not in keep):
        _dump_json(content / "categories.json", {k: v for k, v in c.items() if k in keep})
        dropped += [f"category {k}" for k in gone]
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


def _write_report(path: Path, r: ImportResult, cd_name: str | None, epub_name: str | None) -> None:
    iss = issue(r.issue)
    L = [f"# Import report: issue {r.issue} ({iss.label}, cilt {iss.volume})", ""]
    L.append(f"Sources: `{cd_name or 'no CD'}`, `{epub_name or 'no EPUB'}`. Articles: {len(r.articles)}.")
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
