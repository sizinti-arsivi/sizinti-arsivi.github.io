from pathlib import Path

import pytest

from sizinti.cd import Cd, clean_text, to_int

CD_21_25 = Path(__file__).resolve().parents[2] / "sources" / "extracted" / "cd-21-25"


def numeric(n: int, negative: bool = False) -> bytes:
    """Encode an int the way Access stores "Numeric" columns."""
    words = [(n >> (32 * i)) & 0xFFFFFFFF for i in (3, 2, 1, 0)]
    return bytes([0x80 if negative else 0]) + b"".join(w.to_bytes(4, "little") for w in words)


@pytest.mark.parametrize(
    "value, expected",
    [
        (252, 252),
        (252.0, 252),
        ("252.", 252),
        ("252", 252),
        (" 21. ", 21),
        ("", None),
        ("NULL", None),
        (None, None),
        # real bytes from sayilar.CILTNO (1) and sayilar.YIL (1979)
        (b"\x00" * 13 + b"\x01\x00\x00\x00", 1),
        (b"\x00" * 13 + b"\xbb\x07\x00\x00", 1979),
        (numeric(2**40 + 5), 2**40 + 5),
        (numeric(7, negative=True), -7),
    ],
)
def test_to_int(value, expected):
    assert to_int(value) == expected


def test_to_int_rejects_wrong_length():
    with pytest.raises(ValueError):
        to_int(b"\x00\x01")


def test_clean_text():
    assert clean_text("  NULL ") is None
    assert clean_text("Null") is None
    assert clean_text("0") is None
    assert clean_text(" 01_22.mp3 ") == "01_22.mp3"


needs_cd = pytest.mark.skipif(not CD_21_25.exists(), reason="sources not extracted")


@pytest.fixture(scope="module")
def cd():
    return Cd(CD_21_25)


@needs_cd
def test_issue_252_articles(cd):
    arts = cd.articles_in_issue(252)
    assert len(arts) == 15  # the Ölçü is filed under 522 until fixes are applied
    by_title = {a.title.strip(): a for a in arts}
    a = by_title["Ben Hasan'ın Böbreğiyim"]
    assert (a.id, a.page, a.month, a.year, a.volume) == (3842, 16, 1, 2000, 21)
    assert cd.authors[a.author_id] == "Y. Selim Yılmaz, Prof.Dr."
    assert cd.categories[a.category_id].name == "Tıp"
    assert [x.id for x in cd.articles_in_issue(522)] == [5368]


@needs_cd
def test_issue_252_covers(cd):
    iss = cd.issues[252]
    assert (iss.volume, iss.month, iss.year) == (21, 1, 2000)
    assert iss.cover_front and iss.cover_front.name == "1.jpg" and iss.cover_front.exists()
    assert iss.cover_back and iss.cover_back.name == "2.jpg" and iss.cover_back.exists()


@needs_cd
def test_find_file_ignores_case_and_slashes(cd):
    assert cd.find_file("Resimler/21/12/tmp6D-16.jpg") == cd.find_file("resimler\\21\\12\\TMP6D-16.JPG")
    assert cd.find_file("resimler/3/1/3.jpg") is None


@needs_cd
def test_categories_parent(cd):
    assert cd.categories[38].parent_id == 5  # Tıp under KONULAR
    assert cd.categories[1].parent_id is None  # BAŞYAZI top level


@pytest.mark.skipif(not (SRC_ROOT := CD_21_25.parent).exists(), reason="sources not extracted")
def test_find_file_tolerates_path_typos():
    # real references from the CDs: a doubled slash, and a zero-padded folder
    assert Cd(SRC_ROOT / "cd-11-15").find_file("resimler//13/9/6.jpg") is not None
    assert Cd(SRC_ROOT / "cd-06-10").find_file("resimler/10/01/16.JPG") is not None
    assert Cd(SRC_ROOT / "cd-16-20").find_file("http://localhost/Cilt18-2/resimler/18/4/66.JPG") is not None
    ref = "Resimler/15/01/TEKNOLOJININ BUGUNU-GELECEGIN ISIK KAYNAGI E- LAMBA.JPG"  # file has two spaces
    assert Cd(SRC_ROOT / "cd-11-15").find_file(ref) is not None
