"""Side-by-side review page: the CD's original HTML next to our Markdown, rendered the way the site will."""

import html
import os
import re
from pathlib import Path

import yaml
from markdown_it import MarkdownIt
from mdit_py_plugins.attrs import attrs_plugin
from mdit_py_plugins.container import container_plugin

from .cd import Cd
from .pages import format_pages

CSS = """
body { font-family: Georgia, serif; margin: 0; background: #f4f1ea; color: #222; }
header.top { padding: 12px 20px; background: #222; color: #eee; font-family: system-ui, sans-serif; }
header.top a { color: #9cf; margin-right: 10px; font-size: 13px; }
section.article { border-bottom: 3px solid #999; padding: 16px 20px 32px; }
section.article h2 { font-family: system-ui, sans-serif; margin: 0 0 4px; }
.meta { font: 13px system-ui, sans-serif; color: #555; margin-bottom: 12px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.col { background: #fff; padding: 16px 20px; line-height: 1.6; overflow: hidden; }
.col > h3 { font: bold 12px system-ui, sans-serif; text-transform: uppercase; color: #888; margin: 0 0 8px; }
.col img { max-width: 100%; height: auto; }
.new img { display: block; margin: 1em auto; }
.new img.opening { margin-top: 0; }
.new img.left { float: left; margin: 0.3em 1em 0.5em 0; max-width: 50%; }
.new img.right { float: right; margin: 0.3em 0 0.5em 1em; max-width: 50%; }
.new img.wide { width: 100%; }
.new img.inline { display: inline; margin: 0 0.2em; vertical-align: middle; }
.new hr { border: 0; text-align: center; }
.new hr::after { content: "* * *"; letter-spacing: 0.5em; color: #666; }
.new .center { text-align: center; }
"""


def markdown_renderer() -> MarkdownIt:
    """Same syntax as the site: CommonMark + raw HTML + {.attrs} + ::: center."""
    return MarkdownIt("commonmark", {"html": True}).use(attrs_plugin).use(container_plugin, "center")


def write_review(number: int, cd: Cd, content: Path, out: Path) -> Path:
    issue_dir, image_dir = content / "issues" / str(number), content / "images" / str(number)
    meta = yaml.safe_load((issue_dir / "issue.json").read_text(encoding="utf-8"))
    order = meta["articles"] + ([meta["olcu"]] if meta["olcu"] else [])
    md = markdown_renderer()
    articles_by_id = {a.id: a for a in cd.articles}
    out.parent.mkdir(parents=True, exist_ok=True)
    rel = lambda p: os.path.relpath(p, out.parent)  # noqa: E731

    def original_src(m: re.Match) -> str:
        p = cd.find_file(html.unescape(m.group(2)))
        return f"{m.group(1)}{rel(p) if p else m.group(2)}{m.group(3)}"

    nav, sections = [], []
    for slug in order:
        text = (issue_dir / f"{slug}.md").read_text(encoding="utf-8")
        _, fm, body = text.split("---\n", 2)
        front = yaml.safe_load(fm)
        original = articles_by_id[front["id"]].html
        original = re.sub(r"""(src=["']?)([^"' >]+)(["']?)""", original_src, original, flags=re.I)
        rendered = md.render(body)
        rendered = re.sub(r'src="([^"/]+\.webp)"', lambda m: f'src="{rel(image_dir / m.group(1))}"', rendered)
        info = " · ".join(
            str(x)
            for x in [
                format_pages(front["page"], front.get("page_end")) or "sayfasız",
                front["author"] + (f" (basılı: {front['byline']})" if front["byline"] else ""),
                front["section"],
                front["category"],
                f"ID {front['id']}",
            ]
            if x
        )
        nav.append(f'<a href="#{slug}">{html.escape(front["title"])}</a>')
        sections.append(
            f'<section class="article" id="{slug}"><h2>{html.escape(front["title"])}</h2>'
            f'<div class="meta">{html.escape(info)}</div><div class="cols">'
            f'<div class="col old"><h3>Original (CD)</h3>{original}</div>'
            f'<div class="col new"><h3>Converted (Markdown)</h3>{rendered}</div></div></section>'
        )
    page = (
        f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Review {number}</title>'
        f'<style>{CSS}</style></head><body><header class="top"><b>Issue {number} review</b> · '
        f"{len(order)} articles<br>{''.join(nav)}</header>{''.join(sections)}</body></html>"
    )
    out.write_text(page, encoding="utf-8")
    return out
