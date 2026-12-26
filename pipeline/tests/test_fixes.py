from pathlib import Path

from sizinti.cd import CdArticle, CdCategory
from sizinti.fixes import Fixes

FIXES = Path(__file__).resolve().parents[1] / "fixes.yaml"


def art(id, title, issue=252):
    return CdArticle(id, title, 1, 38, issue, 1, 2000, 21, 2, "<p>x</p>", None)


def test_real_fixes_file_loads():
    f = Fixes(FIXES)
    assert f.title_variants["His Ve Düşünce Ufku"] == "His ve Düşünce Ufku"
    assert 5368 in {int(k) for k in f.cds["cd-21-25"]["articles"]}


def test_issue_252_fixes():
    f = Fixes(FIXES)
    arts = [
        art(5368, "Ölçü veya Yoldaki Işıklar", issue=522),
        art(3843, "Evdeki Sinsi Süşmanlar"),
        art(3840, "bugin.dün.yarın."),
        art(3849, "Öğlun.. Kazakistan'dan..."),
        art(3839, "Biyoteknoloji İdeolojilere Aletmi Oluyor?"),
        art(3842, " Ben Hasan'ın Böbreğiyim "),
    ]
    out, changes = f.apply_articles("cd-21-25", arts)
    by_id = {a.id: a for a in out}
    assert by_id[5368].issue == 252
    assert by_id[3843].title == "Evdeki Sinsi Düşmanlar"
    assert by_id[3840].title == "bugün.dün.yarın."
    assert by_id[3849].title == "Oğlun.. Kazakistan'dan..."
    assert by_id[3839].title == "Biyoteknoloji İdeolojilere Alet mi Oluyor?"
    assert by_id[3842].title == "Ben Hasan'ın Böbreğiyim"  # trimmed, not reported as a fix
    assert {(c.record, c.field) for c in changes} == {
        ("article 5368", "issue"),
        ("article 3843", "title"),
        ("article 3840", "title"),
        ("article 3849", "title"),
        ("article 3839", "title"),
    }
    assert all(c.reason for c in changes)


def test_drop_and_variants():
    f = Fixes(FIXES)
    out, changes = f.apply_articles(
        "cd-21-25",
        [art(571, "uıo", 277), art(569, "Damlalar", 283), art(9, "Internet'ten  Sağlık Haberleri", 278)],
    )
    assert [a.id for a in out] == [9]
    assert out[0].title == "İnternetten Sağlık Haberleri"
    assert sorted(c.field for c in changes) == ["dropped", "dropped", "title"]


def test_other_cd_untouched():
    f = Fixes(FIXES)
    out, changes = f.apply_articles("cd-01-05", [art(3843, "Evdeki Sinsi Süşmanlar")])
    assert out[0].title == "Evdeki Sinsi Süşmanlar" and changes == []


def test_move_categories_under_konular():
    f = Fixes(FIXES)
    cats = {
        44: CdCategory(44, "Din Ve Ahlâk", None),
        38: CdCategory(38, "Tıp", 5),
        1: CdCategory(1, "BAŞYAZI", None),
    }
    out, changes = f.apply_categories("cd-21-25", cats)
    assert out[44].parent_id == 5 and out[1].parent_id is None
    assert [c.record for c in changes] == ["category 44"]


def test_author_override():
    f = Fixes(FIXES)
    o = f.author_override("cd-21-25", 5368)
    assert o["author"] == "M. Fethullah Gülen" and o["byline"] == "Sızıntı" and o["reason"]
    assert f.author_override("cd-21-25", 3842) is None
