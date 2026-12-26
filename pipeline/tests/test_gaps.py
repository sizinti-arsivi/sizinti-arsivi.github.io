import json
from pathlib import Path

from sizinti import gaps


def _article(folder: Path, slug: str, body: str, **fm) -> None:
    head = {"title": slug.title(), "slug": slug, "page": 5, "author": "x", "section": None, "images": []} | fm
    lines = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in head.items())
    (folder / f"{slug}.md").write_text(f"---\n{lines}---\n\n{body}\n", encoding="utf-8")


def test_collects_what_the_sources_lack(tmp_path: Path):
    folder = tmp_path / "issues" / "48"
    folder.mkdir(parents=True)
    (folder / "issue.json").write_text(json.dumps({"covers": {"front": {"src": "f"}, "back": None}}))
    _article(folder, "tam", "Metin var.")
    _article(
        folder, "siir", "![](siir-1.webp){width=1 height=1}", images=["siir-1.webp"], author="bilinmiyor"
    )
    _article(folder, "basliksiz", "Metin.", title="", page=None)
    _article(
        folder, "eksik", "", text_missing="another article's text", to_check=["copy the text from print"]
    )
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "48.md").write_text("## Warnings\n\n- tam: missing image: a/b.jpg\n\n## Images\n")
    g = gaps.collect(tmp_path)
    assert [x.detail for x in g["cover"]] == ["arka kapak"]
    assert [(x.slug, x.detail) for x in g["text"]] == [
        ("eksik", "another article's text"),
        ("siir", "only images (1)"),
    ]
    assert [(x.slug, x.detail) for x in g["check"]] == [("eksik", "copy the text from print")]
    assert [x.slug for x in g["author"]] == ["siir"]
    assert [x.slug for x in g["title"]] == ["basliksiz"] and [x.slug for x in g["page"]] == ["basliksiz"]
    assert [(x.slug, x.detail) for x in g["image"]] == [("tam", "a/b.jpg")]
    out = gaps.write(tmp_path)
    assert (
        "| 48 (Ocak 1983) | s. 5 | [Siir](https://sizinti-arsivi.github.io/sayi/48/siir/) | only images (1) |"
        in out.read_text()
    )
