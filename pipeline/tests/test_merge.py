from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sizinti.cd import Cd, CdArticle, CdCategory
from sizinti.epub import Epub, EpubArticle, parse_header
from sizinti.issues import issue_number, parse_label
from sizinti.merge import match_epub, merge, parse_notes, split_cd_author
from sizinti.slugs import slugify, unique

SRC = Path(__file__).resolve().parents[2] / "sources" / "extracted"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Ben Hasan'ın Böbreğiyim", "ben-hasanin-bobregiyim"),
        ("M. Fethullah Gülen", "m-fethullah-gulen"),
        ("bugün.dün.yarın.", "bugun-dun-yarin"),
        ("İğneyle Kazılan Kuyu: İnsan Genomu", "igneyle-kazilan-kuyu-insan-genomu"),
        ("Kur’an’dan Bir Hakikat Daha", "kurandan-bir-hakikat-daha"),
        ("Din Ve Ahlâk", "din-ve-ahlak"),
        ("ISIK", "isik"),
    ],
)
def test_slugify(text, expected):
    assert slugify(text) == expected


def test_unique():
    assert unique("a", set()) == "a"
    assert unique("a", {"a", "a-2"}) == "a-3"


def test_issue_number_roundtrip():
    assert issue_number(2000, 1) == 252
    assert issue_number(1979, 2) == 1
    assert issue_number(2014, 1) == 420
    assert issue_number(2000, 10) == 261
    assert parse_label("Ocak 2000") == (2000, 1)
    assert parse_label("Foo 2000") is None


def _p(html: str):
    return BeautifulSoup(f"<p>{html}</p>", "html.parser").p


def test_parse_header():
    dot = '<span class="muted"> · </span>'
    assert parse_header(_p(f"M. Fethullah Gülen{dot}BAŞYAZI")) == ("M. Fethullah Gülen", None, "BAŞYAZI")
    title = '<span class="muted"> · <!-- -->Prof.Dr.</span>'
    assert parse_header(_p(f"Arif Sarsılmaz{title}{dot}Biyoteknoloji")) == (
        "Arif Sarsılmaz",
        "Prof.Dr.",
        "Biyoteknoloji",
    )
    assert parse_header(_p(f"{dot}Edebiyat")) == (None, None, "Edebiyat")
    # author and title, no section: the title must not become a category (issue 253)
    assert parse_header(_p(f"Şahin Akkaya{title}")) == ("Şahin Akkaya", "Prof.Dr.", None)
    assert parse_header(_p("Talha Turgut")) == ("Talha Turgut", None, None)
    assert parse_header(None) == (None, None, None)


def test_parse_notes():
    assert parse_notes(("Bu yazı ilk olarak Ekim 2000, 261. sayıda yayımlandı.",)) == (261, [])
    assert parse_notes(("Bu yazı Ocak 2014 sayısında yeniden yayımlandı.",)) == (None, [420])
    assert parse_notes(("Bu yazı Ocak 2014 ve Şubat 2014 sayılarında yeniden yayımlandı.",)) == (
        None,
        [420, 421],
    )


def test_split_cd_author():
    assert split_cd_author(" İ. Hakkı İhsanoğlu, Prof. Dr") == ("İ. Hakkı İhsanoğlu", "Prof. Dr")
    assert split_cd_author("SIZINTI") == ("Sızıntı", None)
    assert split_cd_author(None) == (None, None)


def cd_art(author_id=1, category_id=38):
    return CdArticle(1, "T", author_id, category_id, 252, 1, 2000, 21, 2, "<p>x</p>", None)


CATS = {1: CdCategory(1, "BAŞYAZI", None), 26: CdCategory(26, "İçtimai", 5), 38: CdCategory(38, "Tıp", 5)}


def test_house_byline_becomes_epub_author():
    e = EpubArticle("y.xhtml", "T", "M. Fethullah Gülen", None, "BAŞYAZI")
    m = merge(cd_art(author_id=7, category_id=26), {7: "SIZINTI"}, CATS, e)
    assert (m.author, m.byline, m.section, m.category_id) == ("M. Fethullah Gülen", "Sızıntı", "basyazi", 26)
    assert m.sources == {"category": "cd", "section": "epub", "author": "epub"}


def test_cd_author_kept_and_difference_warned():
    e = EpubArticle("y.xhtml", "T", "Someone Else", None, "Tıp")
    m = merge(cd_art(), {1: "Arif Sarsılmaz, Prof.Dr."}, CATS, e)
    assert (m.author, m.author_title, m.byline) == ("Arif Sarsılmaz", "Prof.Dr.", None)
    assert m.warnings


def test_unknown_author_and_missing_category():
    e = EpubArticle("y.xhtml", "T", None, None, "Tarih")
    m = merge(cd_art(author_id=4, category_id=56), {}, CATS, e)
    assert m.author is None and m.sources["author"] == "none"
    assert (m.category_id, m.category_name, m.sources["category"]) == (None, "Tarih", "epub")


needs_src = pytest.mark.skipif(not (SRC / "cd-21-25").exists(), reason="sources not extracted")


@needs_src
def test_issue_252_matches_epub():
    cd, ep = Cd(SRC / "cd-21-25"), Epub(SRC / "epub-1999-2003")
    arts = cd.articles_in_issue(252)
    matched = match_epub({a.id: a.title for a in arts}, ep.articles_for("Ocak 2000"))
    assert len(matched) == 15
    by_title = {a.title.strip(): a for a in arts}
    for t in ["Bir Sorgulama", "Sır Burcu", "SAMT"]:
        a = by_title[t]
        m = merge(a, cd.authors, cd.categories, matched[a.id])
        assert (m.author, m.byline) == ("M. Fethullah Gülen", "Sızıntı"), t
    samt = merge(by_title["SAMT"], cd.authors, cd.categories, matched[by_title["SAMT"].id])
    assert samt.section == "kalbin-zumrut-tepeleri" and samt.republished_in == [420]
    sorgu = merge(by_title["Bir Sorgulama"], cd.authors, cd.categories, matched[by_title["Bir Sorgulama"].id])
    assert sorgu.section == "basyazi" and sorgu.glosses


def test_cd_author_without_letters_is_no_author():
    assert split_cd_author(".") == (None, None)


def test_cd_author_with_trailing_title_and_no_comma():
    assert split_cd_author("Suat Yıldırım Doç. Dr.") == ("Suat Yıldırım", "Doç. Dr.")
    assert split_cd_author("Rıdvan Özel İnş.Yük.Müh.") == ("Rıdvan Özel", "İnş.Yük.Müh.")
    assert split_cd_author("Dr. Polat Has") == ("Dr. Polat Has", None)
    assert split_cd_author("B.N.") == ("B.N.", None)


def test_epub_author_with_trailing_title():
    # the EPUB writes the CD's comma-less "Suat Yıldırım Doç. Dr." as one name: no false warning
    e = EpubArticle("y.xhtml", "T", "Suat Yıldırım Doç. Dr.", None, "Tıp")
    m = merge(cd_art(), {1: "Suat Yıldırım Doç. Dr."}, CATS, e)
    assert (m.author, m.author_title, m.warnings) == ("Suat Yıldırım", "Doç. Dr.", [])
    m = merge(cd_art(author_id=7), {7: "SIZINTI"}, CATS, e)
    assert (m.author, m.author_title, m.byline) == ("Suat Yıldırım", "Doç. Dr.", "Sızıntı")
