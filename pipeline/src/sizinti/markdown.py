"""Convert the CD's article HTML to Markdown (mapping in specs/TECH-SPEC.md, "Article body format").

The source has no print layout, only flowing text with images. We keep what carries meaning: paragraphs,
line breaks (poems), bold/italic, centered blocks, images in their place, sup/sub, tables, links.
Fonts, spans, inline styles and Word markup are dropped; the site's CSS does the styling.

Images get a class from their role:
  .opening  the first image, alone at the top: the printed article opening (title art + author)
  .left / .right / .center  from align=
  .wide     width ≥ 600
  .inline   inside a line of text (e.g. an Arabic verse mid-sentence)
"""

import re
from collections.abc import Callable
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

BR = "\x00BR\x00"  # hard line break marker while assembling a paragraph
BLOCK_TAGS = {"p", "div", "li", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "dd", "dt"}
UNWRAP_TAGS = {"html", "body", "font", "span", "o:p", "u", "small", "big", "ul", "ol", "dl", "nobr"}

# Image callback: original src → (new file name, width, height), or None when the file is missing.
ImageResolver = Callable[[str], tuple[str, int, int] | None]


@dataclass
class Result:
    markdown: str
    warnings: list[str] = field(default_factory=list)


def _escape(text: str) -> str:
    text = text.replace("\\", "\\\\")
    text = re.sub(r"([*_`\[\]<])", r"\\\1", text)
    return re.sub(r"&(?=[a-zA-Z#][a-zA-Z0-9]*;)", "&amp;", text)


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\xa0", " ").replace("\xad", ""))


def _wrap(inner: str, mark: str) -> str:
    """Emphasis that stays valid Markdown: whitespace outside the markers, one span per line."""
    parts = []
    for seg in inner.split(BR):
        core = seg.strip()
        if not core:
            parts.append(seg)
            continue
        lead = seg[: len(seg) - len(seg.lstrip())]
        trail = seg[len(seg.rstrip()) :]
        parts.append(f"{lead}{mark}{core}{mark}{trail}")
    return BR.join(parts)


class _Converter:
    def __init__(self, resolve_image: ImageResolver):
        self.resolve_image = resolve_image
        self.blocks: list[str] = []
        self.current: list[str] = []
        self.warnings: list[str] = []
        self.seen_content = False  # anything emitted yet (for detecting the opening image)

    # --- blocks -------------------------------------------------------------------------------------
    def flush(self):
        text = "".join(self.current)
        self.current = []
        lines = [ln.strip() for ln in text.split(BR)]
        para: list[str] = []
        for ln in lines + [""]:
            if ln:
                para.append(ln)
            elif para:
                self.blocks.append("\\\n".join(para))
                para = []

    def block(self, node: Tag):
        self.flush()
        for child in node.children:
            self.walk(child)
        self.flush()

    # --- inline -------------------------------------------------------------------------------------
    def inline(self, node: Tag) -> str:
        saved, self.current = self.current, []
        for child in node.children:
            self.walk(child)
        out, self.current = "".join(self.current), saved
        return out

    def image(self, img: Tag) -> str:
        src = (img.get("src") or "").strip()
        if not src:
            return ""
        resolved = self.resolve_image(src)
        if resolved is None:
            self.warnings.append(f"missing image: {src}")
            return ""
        name, w, h = resolved
        container = img.find_parent(["p", "div", "center", "li", "td"]) or img.parent
        has_text = bool(container and container.get_text(strip=True))
        align = (img.get("align") or "").lower()
        width = int(img["width"]) if str(img.get("width", "")).isdigit() else None
        if not self.seen_content and not has_text and not self.blocks and not "".join(self.current).strip():
            cls = "opening"
        elif width and width >= 600:
            cls = "wide"
        elif align in ("left", "right", "center"):
            cls = align
        elif has_text:
            cls = "inline"
        else:
            cls = None
        self.seen_content = True
        attrs = " ".join(filter(None, [f".{cls}" if cls else None, f"width={w}", f"height={h}"]))
        return f"![]({name}){{{attrs}}}"

    def walk(self, node):
        if isinstance(node, Comment):
            return
        if isinstance(node, NavigableString):
            text = _clean(str(node))
            if text.strip():
                self.seen_content = True
            self.current.append(_escape(text))
            return
        if not isinstance(node, Tag):
            return
        tag = node.name.lower()
        if tag == "br":
            self.current.append(BR)
        elif tag in BLOCK_TAGS:
            self.block(node)
        elif tag in ("b", "strong"):
            self.current.append(_wrap(self.inline(node), "**"))
        elif tag in ("i", "em"):
            self.current.append(_wrap(self.inline(node), "*"))
        elif tag == "img":
            self.current.append(self.image(node))
        elif tag in ("sup", "sub"):
            self.current.append(f"<{tag}>{self.inline(node).strip()}</{tag}>")
        elif tag == "a":
            inner, href = self.inline(node), (node.get("href") or "").strip()
            self.current.append(f"[{inner.strip()}]({href})" if href and inner.strip() else inner)
        elif tag == "center":
            self.flush()
            self.blocks.append("::: center")
            self.block(node)
            self.blocks.append(":::")
        elif tag == "table":
            self.flush()
            for t in node.find_all(True):
                t.attrs = {}
            node.attrs = {}
            self.blocks.append(_clean(str(node)).replace("> <", "><"))
            self.seen_content = True
        elif tag == "hr":
            self.flush()
            self.blocks.append("* * *")
        else:
            if tag not in UNWRAP_TAGS:
                self.warnings.append(f"unknown tag <{tag}> unwrapped")
            for child in node.children:
                self.walk(child)


_SEPARATOR = re.compile(r"^(\\\*\s*){3,}$")  # "* * *" as escaped text
_LINE_START = re.compile(r"^(#{1,6}\s|[-+]\s|>|\d+[.)]\s)")


def _fix_line_starts(block: str) -> str:
    """Stop text lines from turning into headings, lists or quotes."""
    out = []
    for line in block.split("\n"):
        m = _LINE_START.match(line)
        if m:
            s = m.group(0)
            if s[0].isdigit():
                line = re.sub(r"^(\d+)([.)])", r"\1\\\2", line)
            else:
                line = "\\" + line
        out.append(line)
    return "\n".join(out)


def html_to_markdown(html: str, resolve_image: ImageResolver) -> Result:
    soup = BeautifulSoup(html, "html.parser")
    conv = _Converter(resolve_image)
    for child in list(soup.children):
        conv.walk(child)
    conv.flush()
    blocks = []
    for b in conv.blocks:
        if _SEPARATOR.match(b):
            blocks.append("* * *")
        elif b.startswith(("::: center", ":::", "<table", "* * *")):
            blocks.append(b)
        else:
            blocks.append(_fix_line_starts(b))
    md = "\n\n".join(blocks).strip() + "\n"
    return Result(md, conv.warnings)
