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
    meta = {"covers": {"front": {"src": "f"}, "back": None}, "sources": {"cd": "cd-01-05", "epub": None}}
    (folder / "issue.json").write_text(json.dumps(meta))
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


def test_epub_only_issue_gets_one_row_per_gap(tmp_path: Path):
    folder = tmp_path / "issues" / "388"
    folder.mkdir(parents=True)
    meta = {"covers": {"front": None, "back": None}, "sources": {"cd": None, "epub": "epub-2009-2013"}}
    (folder / "issue.json").write_text(json.dumps(meta))
    _article(folder, "a", "Metin.", page=None)
    _article(folder, "b", "Metin.", page=None)
    g = gaps.collect(tmp_path)
    assert [x.detail for x in g["cover"]] == ["ön kapak ve arka kapak"]
    assert [x.detail for x in g["page"]] == ["no page numbers in the EPUB (articles are in printed order)"]
    assert [x.detail for x in g["image"]] == ["no images in the EPUB for this issue"]


def test_a_look_at_the_printed_issue_settles_rows(tmp_path: Path):
    folder = tmp_path / "issues" / "355"
    folder.mkdir(parents=True)
    meta = {"covers": {}, "sources": {"cd": None, "epub": "epub-2004-2008"}}
    meta["printed"] = {"olcu": False, "missing": [{"page": 358, "title": "Damlalar"}]}
    (folder / "issue.json").write_text(json.dumps(meta))
    _article(folder, "a", "Metin.", page=314)
    _article(folder, "b", "Metin.", page=316)
    g = gaps.collect(tmp_path)
    assert [(x.page, x.detail) for x in g["text"]] == [(358, "printed, but not in the EPUB: Damlalar")]
    assert g["page"] == []
    _article(folder, "c", "Metin.", page=None)
    details = [x.detail for x in gaps.collect(tmp_path)["page"]]
    assert details == ["page numbers known for only 2 of 3 articles"]
