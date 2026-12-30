"""What the sources could not give us, as a work list for checking against the printed issues.

Written to content/reports/to-recover.md after every import, from the content and the import reports, so it
always matches what is on the site. Each row names the issue, page and article to look up in print.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from .issues import issue as issue_info

UNKNOWN_AUTHOR = "bilinmiyor"
SITE = "https://sizinti-arsivi.github.io"  # links work from GitHub too; change with a custom domain
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?")
_WARNING = re.compile(r"^- ([^:]+): (.+)$")


@dataclass
class Gap:
    issue: int
    page: int | None
    title: str
    slug: str
    detail: str


def _front_matter(md: Path) -> tuple[dict, str]:
    text = md.read_text(encoding="utf-8")
    _, head, body = text.split("---\n", 2)
    return yaml.safe_load(head), body


def _report_warnings(report: Path) -> list[tuple[str, str]]:
    if not report.exists():
        return []
    text = report.read_text(encoding="utf-8")
    section = text.split("## Warnings", 1)[-1].split("\n## ", 1)[0]
    return [(m[1], m[2]) for line in section.splitlines() if (m := _WARNING.match(line))]


def _gap(n: int, fm: dict, detail: str) -> Gap:
    return Gap(n, fm.get("page"), fm.get("title") or "", fm["slug"], detail)


def collect(content: Path) -> dict[str, list[Gap]]:
    gaps: dict[str, list[Gap]] = {k: [] for k in KINDS}
    for folder in sorted(
        (content / "issues").iterdir(), key=lambda p: int(p.name) if p.name.isdigit() else 0
    ):
        if not folder.name.isdigit():
            continue
        n = int(folder.name)
        meta = json.loads((folder / "issue.json").read_text(encoding="utf-8"))
        epub_only = not (meta.get("sources") or {}).get("cd")  # 2004–2016: no pages, covers or Ölçü
        missing = [side for side in ("front", "back") if not (meta.get("covers") or {}).get(side)]
        if missing:
            names = {"front": "ön kapak", "back": "arka kapak"}
            gaps["cover"].append(Gap(n, None, "", "", " ve ".join(names[x] for x in missing)))
        weak = {
            "thumbnail": "only a small thumbnail",
            "mockup": "only a tilted photo of the magazine",
            "straightened": "only a small photo of the magazine, straightened",
            "no-text": "the image lacks its printed text",
            "no-logo": "the artwork without logo and barcode",
        }
        for side in ("front", "back"):
            if note := ((meta.get("covers") or {}).get(side) or {}).get("note"):
                name = "ön kapak" if side == "front" else "arka kapak"
                gaps["cover"].append(
                    Gap(n, None, "", "", f"{name}: {weak.get(note, note)}, needs a better scan")
                )
        if epub_only:
            printed = meta.get("printed") or {}  # what a look at the printed issue settled
            if printed.get("olcu") is not False:
                gaps["text"].append(
                    Gap(n, None, "", "", "no Ölçü veya Yoldaki Işıklar in the EPUB (if it was printed)")
                )
            for m in printed.get("missing") or []:
                gaps["text"].append(Gap(n, m["page"], "", "", f"printed, but not in the EPUB: {m['title']}"))
            if not any((folder.parent.parent / "images" / folder.name).glob("[!c]*.webp")):
                gaps["image"].append(Gap(n, None, "", "", "no images in the EPUB for this issue"))
        articles = {}
        for md in sorted(folder.glob("*.md")):
            fm, body = _front_matter(md)
            articles[fm["slug"]] = fm
            if not (fm.get("title") or "").strip():
                gaps["title"].append(_gap(n, fm, "no title in the sources"))
            if fm.get("author") == UNKNOWN_AUTHOR:
                gaps["author"].append(_gap(n, fm, "no author in the sources"))
            if fm.get("page") is None and fm.get("section") != "olcu" and not epub_only:
                gaps["page"].append(_gap(n, fm, "no page number"))
            for check in fm.get("to_check") or []:
                gaps["check"].append(_gap(n, fm, check))
            text = _IMAGE.sub("", body)
            if fm.get("text_missing"):
                pass  # listed below with its reason
            elif not re.search(r"[^\W\d_]", text):
                images = len(fm.get("images") or [])
                gaps["text"].append(_gap(n, fm, f"only images ({images})" if images else "empty"))
            if fm.get("text_missing"):  # set by a fix when the sources hold another article's text
                gaps["text"].append(_gap(n, fm, fm["text_missing"]))
        if epub_only:
            known = sum(fm.get("page") is not None for fm in articles.values())
            if not known:
                detail = "no page numbers in the EPUB (articles are in printed order)"
                gaps["page"].append(Gap(n, None, "", "", detail))
            elif known < len(articles):
                detail = f"page numbers known for only {known} of {len(articles)} articles"
                gaps["page"].append(Gap(n, None, "", "", detail))
        for slug, warning in _report_warnings(content / "reports" / f"{n}.md"):
            fm = articles.get(slug, {})
            gap = Gap(n, fm.get("page"), fm.get("title") or slug, slug, warning)
            if warning.startswith("missing image: "):
                gap.detail = warning.removeprefix("missing image: ")
                gaps["image"].append(gap)
            elif warning.startswith("category ID"):
                gaps["category"].append(gap)
    return gaps


KINDS = {
    "check": "Corrections and guesses to check in print",
    "image": "Images missing",
    "text": "Text missing (or only as images, so not searchable)",
    "author": "Author unknown",
    "title": "Title missing",
    "category": "Category missing",
    "page": "Page number missing",
    "cover": "Cover missing",
}


def write(content: Path, out: Path | None = None) -> Path:
    out = out or content / "reports" / "to-recover.md"
    gaps = collect(content)
    total = sum(len(v) for v in gaps.values())
    lines = [
        "# To recover from the printed issues",
        "",
        "What the CDs and EPUBs could not give us. Every row is something to look up in the printed",
        "magazine: the issue, the page, and the article. Generated by the pipeline after each import "
        "(`pipeline/src/sizinti/gaps.py`); don't edit by hand. Fix a row by adding the correction to "
        "`pipeline/fixes.yaml` (or the missing file to the sources) and re-importing.",
        "",
        "| What | Rows |",
        "|---|---|",
    ]
    lines += [f"| [{title}](#{kind}) | {len(gaps[kind])} |" for kind, title in KINDS.items()]
    lines += [f"| **Total** | **{total}** |"]
    for kind, title in KINDS.items():
        rows = gaps[kind]
        lines += ["", f'<a id="{kind}"></a>', "", f"## {title} ({len(rows)})", ""]
        if not rows:
            lines.append("None.")
            continue
        lines += ["| Issue | Page | Article | Detail |", "|---|---|---|---|"]
        for r in rows:
            label = issue_info(r.issue).label
            link = (
                f"[{r.title or r.slug}]({SITE}/sayi/{r.issue}/{r.slug}/)"
                if r.slug
                else f"[sayı]({SITE}/sayi/{r.issue}/)"
            )
            page = f"s. {r.page}" if r.page else "–"
            lines.append(f"| {r.issue} ({label}) | {page} | {link} | {r.detail} |")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
