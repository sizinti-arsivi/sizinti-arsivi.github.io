from pathlib import Path

import pytest

from sizinti.fixes import Fixes
from sizinti.importer import Gathered, _add_printed_articles, _apply_printed, _page_ends
from sizinti.merge import Article

FIXES = Path(__file__).resolve().parents[1] / "fixes.yaml"


def _gathered(printed: dict, ids: range) -> Gathered:
    articles = [Article(i, f"T{i}", 355, None, "", None, author="Sızıntı") for i in ids]
    return Gathered("epub", articles, [], printed=printed)


def test_pages_set_the_order_and_the_ranges():
    printed = {
        "from": "contents page",
        "articles": {
            1: {"page": 10, "byline": "Sızıntı"},
            2: {"page": 20, "title": "İki"},
            3: {"page": 14, "page_end": 16},
            4: {"page": 16},
            5: {"page": 11, "box": True},
        },
        "missing": [{"page": 19, "title": "Bulmaca"}, {"page": 17, "title": "Kitaplık", "box": True}],
    }
    g = _gathered(printed, range(1, 6))
    _apply_printed(g, 355)
    assert [a.id for a in g.articles] == [1, 5, 3, 4, 2]
    # 5 is a box on a page of 1; 3 ends where 4 starts; the puzzle ends 4, the box on p. 17 does not
    assert _page_ends(g) == {1: 13, 5: 11, 3: 16, 4: 18, 2: None}
    assert (g.articles[0].byline, g.articles[-1].title) == ("Sızıntı", "İki")
    assert g.articles[-1].sources == {"page": "print", "title": "print"}
    assert ("title", "T2", "İki", "contents page") in {(c.field, c.old, c.new, c.reason) for c in g.changes}


def test_one_known_page_leaves_the_order():
    g = _gathered({"from": "x", "articles": {2: {"page": 5}}}, range(1, 4))
    _apply_printed(g, 355)
    assert [(a.id, a.page) for a in g.articles] == [(1, None), (2, 5), (3, None)]


def test_an_article_the_epub_lacks(tmp_path):
    (tmp_path / "355-12.html").write_text("<p>Metin</p>", encoding="utf-8")
    entry = {"id": 355012, "page": 12, "title": "Eksik", "author": "A B", "category": "Sinema"}
    printed = {"from": "x", "articles": {1: {"page": 10}, 2: {"page": 14}}}
    g = _gathered(printed | {"added": [entry | {"text": "355-12.html"}]}, range(1, 3))
    _add_printed_articles(g, 355, tmp_path)
    _apply_printed(g, 355)
    assert [(a.id, a.page) for a in g.articles] == [(1, 10), (355012, 12), (2, 14)]
    added = g.articles[1]
    assert (added.html, added.text_root, added.sources["text"]) == ("<p>Metin</p>", tmp_path, "print")
    assert _page_ends(g)[355012] == 13


def test_an_unknown_article_is_an_error():
    with pytest.raises(ValueError, match="355"):
        _apply_printed(_gathered({"from": "x", "articles": {9: {"page": 5}}}, range(1, 3)), 355)


def test_fixes_yaml_printed_blocks():
    allowed = {"page", "page_end", "box", "title", "author", "author_title", "byline"}
    for number, block in Fixes(FIXES).printed.items():
        assert block["from"] and all(set(e) <= allowed and "page" in e for e in block["articles"].values()), (
            number
        )
        assert all({"page", "title"} <= set(m) for m in block.get("missing") or [])
