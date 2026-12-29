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

import html
import re
from collections.abc import Callable
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, Comment, Declaration, Doctype, NavigableString, ProcessingInstruction, Tag

BR = "\x00BR\x00"  # hard line break marker while assembling a paragraph
BLOCK_TAGS = {"p", "div", "li", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "dd", "dt"}
UNWRAP_TAGS = {
    "html",
    "body",
    "font",
    "span",
    "o:p",
    "u",
    "small",
    "big",
    "ul",
    "ol",
    "dl",
    "nobr",
    "tbody",
    "tr",
    "td",
    "th",
}
# Elements whose content is not article text (Word's style sheets, scripts, head matter).
DROP_TAGS = {"style", "script", "head", "title", "meta", "link", "xml"}
# Kept inside tables (which are copied as HTML); anything else in a table is unwrapped.
TABLE_TAGS = {"table", "thead", "tbody", "tr", "td", "th", "caption", "colgroup", "col", "p", "br"}
TABLE_TAGS |= {"b", "strong", "i", "em", "sup", "sub"}
# Real markup in the source: HTML, plus Word's namespaced tags (o:p, st1:…, v:…, w:…).
KNOWN_TAGS = (
    BLOCK_TAGS
    | UNWRAP_TAGS
    | DROP_TAGS
    | {
        "br",
        "b",
        "strong",
        "i",
        "em",
        "img",
        "sup",
        "sub",
        "abbr",
        "a",
        "center",
        "table",
        "thead",
        "hr",
        "pre",
        "tt",
        "s",
        "strike",
        "caption",
        "col",
        "colgroup",
        "dl",
    }
)
_PSEUDO_TAG = re.compile(r"<(/?)([^\s<>/!]+)")

# Some cd-21-25 articles have tag and attribute names garbled into "±" + a letter (the EPUBs show the
# same text). The structure gives them away: ±Ğ wraps footnote numbers, ±Ñ ±Ò="…" wraps a word with
# its gloss, ±Ó border="1" wraps table rows, ±Î stands alone where a line break goes.
_GARBLED = [
    (re.compile(r"<±Ñ\s+±Ò=(\"[^\"]*\"|'[^']*')\s*>"), r"<abbr title=\1>"),
    (re.compile(r"</±[ÑÒ]>"), "</abbr>"),
    (re.compile(r"<(/?)±Ğ>"), r"<\1sup>"),
    (re.compile(r"<(/?)±Ó\b"), r"<\1table"),
    (re.compile(r"<±Î>"), "<br>"),
]


def _restore_garbled_tags(html: str) -> str:
    html = re.sub(r"<%.*?%>", "", html, flags=re.S)  # ASP.NET page directives pasted with the text
    for pattern, repl in _GARBLED:
        html = pattern.sub(repl, html)
    return html


def _escape_pseudo_tags(html: str) -> tuple[str, list[str]]:
    """Text like "<yaratılmışlar>" in the source would be read as a tag and its word lost: escape it.

    Returns the HTML and the names that were kept as text, for the report.
    """
    kept: list[str] = []

    def fix(m: re.Match) -> str:
        name = m.group(2).lower()
        if name in KNOWN_TAGS or ":" in name:
            return m.group(0)
        if not m.group(1):
            kept.append(m.group(2))
        return "&lt;" + m.group(1) + m.group(2)

    return _PSEUDO_TAG.sub(fix, html), kept


def _public_path(src: str) -> str:
    """A local Windows path names the typist's account (C:\\DOCUME~1\\<user>\\…): keep the file name only."""
    if re.match(r"(?i)^(file:|[a-z]:\\)", src):
        name = re.split(r"[\\/]", src)[-1]
        return f"(Word temp file on the typist's PC) {name}"
    return src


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
        self.anchors: set[str] = set()  # in-page link targets that exist in the article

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
            self.warnings.append(f"missing image: {_public_path(src)}")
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
        # Word writes <?xml:namespace prefix = o ?> before its tags; bs4 reads it as a kind of text
        if isinstance(node, (Comment, ProcessingInstruction, Declaration, Doctype)):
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
        if tag in DROP_TAGS:
            return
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
        elif tag == "abbr":
            title = html.escape(_clean(node.get("title") or "").strip(), quote=True)
            inner = self.inline(node)
            self.current.append(f'<abbr title="{title}">{inner}</abbr>' if title else inner)
        elif tag == "a":
            inner, href = self.inline(node), (node.get("href") or "").strip()
            name = node.get("name") or node.get("id")
            if name in self.anchors:
                self.current.append(f'<a id="{html.escape(name, quote=True)}"></a>')
            if href.startswith("#") and href[1:] not in self.anchors:
                href = ""  # Word footnote links whose footnote text was not copied in
            self.current.append(f"[{inner.strip()}]({href})" if href and inner.strip() else inner)
        elif tag == "center":
            self.flush()
            self.blocks.append("::: center")
            self.block(node)
            self.blocks.append(":::")
        elif tag == "table":
            self.flush()
            for x in node.find_all(string=lambda x: isinstance(x, (Comment, ProcessingInstruction))):
                x.extract()
            for t in node.find_all(True):
                if t.name.lower() in TABLE_TAGS:
                    t.attrs = {}
                else:
                    t.unwrap()  # <font>, <span>, Word's <o:p>
            node.attrs = {}
            self.blocks.append(_clean(str(node)).replace("> <", "><"))
            self.seen_content = True
        elif tag == "hr":
            self.flush()
            self.blocks.append("* * *")
        else:
            if tag not in UNWRAP_TAGS and ":" not in tag:  # Word's st1:/o:/v:/w: tags are harmless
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


# Characters typed in the Symbol font: the CD stores "p" and shows "π". Only the ones that occur; "¹" (≠) is
# left alone because its one use makes no sense that way (print check, issue 48).
_SYMBOL = str.maketrans("abgjpm@Ö¥", "αβγφπμ≅√∞")
_SYMBOL_FONT = re.compile(r"(?:^|;)\s*font-family:\s*[\"']?symbol", re.I)


def _translate_symbol_font(soup: BeautifulSoup) -> None:
    for text in soup.find_all(string=True):
        for tag in text.parents:
            face, style = tag.get("face"), tag.get("style") or ""
            if face or re.search(r"(?:^|;)\s*font-family:", style, re.I):
                if (face or "").lower().startswith("symbol") or _SYMBOL_FONT.search(style):
                    text.replace_with(text.translate(_SYMBOL))
                break


def html_to_markdown(html: str, resolve_image: ImageResolver) -> Result:
    escaped, kept = _escape_pseudo_tags(_restore_garbled_tags(html))
    soup = BeautifulSoup(escaped, "html.parser")
    _translate_symbol_font(soup)
    conv = _Converter(resolve_image)
    links = {
        a["href"].strip()[1:] for a in soup.find_all("a", href=True) if a["href"].strip().startswith("#")
    }
    conv.anchors = links & {a.get("name") or a.get("id") for a in soup.find_all("a")}
    conv.warnings.extend(f"kept as text: <{name}>" for name in kept)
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
