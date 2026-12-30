from pathlib import Path

import pytest

from sizinti.cd import CdArticle, CdCategory
from sizinti.fixes import Fixes, author_names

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


def test_title_rules_apply_after_corrections():
    f = Fixes(FIXES)
    out, changes = f.apply_articles(
        "cd-06-10",
        [art(1, "Vagon Ve Lokomotif"), art(2, "Kudret Mucizesi : Ağız Sütü"), art(3, "VÜCÛD VE RUH")],
    )
    assert [a.title for a in out] == ["Vagon ve Lokomotif", "Kudret Mucizesi: Ağız Sütü", "VÜCÛD VE RUH"]
    assert [c.field for c in changes] == ["title", "title"]


def test_volume_1_20_decisions():
    f = Fixes(FIXES)
    out, changes = f.apply_articles(
        "cd-16-20",
        [
            art(2262, "His Ve Düşüne Ufku", 212),
            art(2297, "Yağma Sofrası", 211),
            art(4490, "Avae Günlerle Gelen Uyarı"),
        ],
    )
    assert [(a.id, a.title) for a in out] == [
        (2262, "His ve Düşünce Ufku"),
        (4490, "Avare Günlerle Gelen Uyarı"),
    ]
    assert f.article_fix("cd-16-20", 2262)["text"] == "missing"
    assert f.checks("cd-16-20", 2262) == [
        "text missing: copy it from print; also confirm which of the two owns the text"
    ]
    assert f.article_fix("cd-11-15", 985)["section"] is None
    assert f.checks("cd-16-20", 1) == []


def test_titles_drop_soft_hyphens():
    from sizinti.fixes import normalize_title

    assert normalize_title("İnsanı Tanımada Kıyafetnâme\xadler ") == "İnsanı Tanımada Kıyafetnâmeler"


def test_series_number_rule():
    from sizinti.fixes import series_number

    assert series_number("VÜCÛD-1") == "VÜCÛD - 1"
    assert (
        series_number("İnsan Denen Meçhul-40 (Pankreas Hormonları)")
        == "İnsan Denen Meçhul - 40 (Pankreas Hormonları)"
    )
    assert (
        series_number("Modern Fizik Işığında Kâinat-1(Tesadüf)")
        == "Modern Fizik Işığında Kâinat - 1 (Tesadüf)"
    )
    assert series_number("Vücut ve Zaman-1: Zamanlamaya Dikkat") == "Vücut ve Zaman - 1: Zamanlamaya Dikkat"
    assert series_number("Sağlık-Bilim-Teknoloji") == "Sağlık-Bilim-Teknoloji"
    assert series_number("Sitokrom P450 Enzimlerinin Sırları") == "Sitokrom P450 Enzimlerinin Sırları"
    # inside brackets, and with an en dash
    assert (
        series_number("Moleküler Makineleri Kim Yapıyor ? (Bilim 'Yaratılış' Diyor-28)")
        == "Moleküler Makineleri Kim Yapıyor ? (Bilim 'Yaratılış' Diyor - 28)"
    )
    assert (
        series_number("Makroevrim (Bilim 'Yaratılış' Diyor–19)")
        == "Makroevrim (Bilim 'Yaratılış' Diyor - 19)"
    )
    assert series_number("Bilim 'Yaratılış' Diyor–26") == "Bilim 'Yaratılış' Diyor - 26"
    # number ranges are not series numbers
    assert series_number("Birinci Dünya Savaşı (1914-1918)") == "Birinci Dünya Savaşı (1914-1918)"
    assert series_number("Balkan Savaşı 1912–1913") == "Balkan Savaşı 1912–1913"


def test_restore_letters():
    from sizinti.fixes import restore_letters

    rule = {
        "letters": {"å": "A", "É": "..."},
        "quote_letter": "i",
        "keep": ['"hayat"', 'Yeni İnsan"'],
        "words": ['felsef"', 'insan"', 'hayat"', 'itm"nan', 'din"', 'ahlak"'],
    }

    def restored(html):
        return restore_letters(html, rule)

    assert restored('Bohr, felsef" tartışmalara') == ("Bohr, felsefi tartışmalara", 1)
    assert restored('yaşlılıkta itm"nan içinde, İnsan" değerler') == (
        "yaşlılıkta itminan içinde, İnsani değerler",
        2,
    )
    # real quotation marks stay, also around a word that is damaged elsewhere
    assert restored('"ölüm", "hayat", "varlık"') == ('"ölüm", "hayat", "varlık"', 0)
    assert restored('uygun "Yeni İnsan" modeli') == ('uygun "Yeni İnsan" modeli', 0)
    assert restored('"din" ve ahlak" bilgi"yi') == ('"dini ve ahlaki bilgi"yi', 2)
    # attributes are not text
    assert restored('<p class="insan">hayat" önemi</p>') == ('<p class="insan">hayati önemi</p>', 1)
    assert restored("ådeta acı çekiyorÉ") == ("Adeta acı çekiyor...", 2)


def test_decoders():
    from sizinti.fixes import restore_letters

    def decoded(name, html):
        return restore_letters(html, {"decode": [name]})[0]

    assert decoded("utf8", "MoliÃ¨re, AndrÃ© 180Âº â\x80\x93ki") == "Molière, André 180º –ki"
    assert decoded("utf8", "kâinât, mânâ, café") == "kâinât, mânâ, café"
    assert decoded("punctuation", "\x93hak yolcusu\x94 O\x92nu") == "“hak yolcusu” O’nu"
    assert decoded("turkish", "Tapýnaðýn, Ýstanbul, Þifa") == "Tapınağın, İstanbul, Şifa"
    assert decoded("soft_hyphens", "yön¬len¬di¬ril") == "yönlendiril"
    assert decoded("semicolons", "Texas A&amp;M; ve a &lt; b") == "Texas A&amp;M ve a &lt; b"
    assert decoded("number_dashes", "(1587?1629) mi?4") == "(1587–1629) mi?4"
    assert decoded("apostrophes", "Allah?ın kulu mu? x.php?name=a") == "Allah'ın kulu mu? x.php?name=a"
    assert decoded("turkish", '<img src="Ý.jpg">Ý') == '<img src="Ý.jpg">İ'


def test_damaged_letters_rules_are_scoped():
    f = Fixes(FIXES)
    assert f.restore_letters(257, 'felsef" ålu İmran, tabi" ki')[0] == "felsefî Âl-i İmran, tabiî ki"
    assert f.restore_letters(258, 'felsef" Allah?ın')[0] == 'felsef" Allah?ın'
    assert all(rule["issues"] and rule["reason"] for rule in f.damaged_letters)


def test_stray_opening_quote():
    from sizinti.fixes import restore_letters

    def opened(html):
        return restore_letters(html, {"stray_opening": ["Kanın bir", '"İnsanın']})

    # the first word may be a gloss; a later quotation of the same words stays
    assert opened('<p>Sesli Dinle</p><p class="lead">"<span>Kanın</span> bir ömür</p><p>"Kanın bir"</p>') == (
        '<p>Sesli Dinle</p><p class="lead"><span>Kanın</span> bir ömür</p><p>"Kanın bir"</p>',
        1,
    )
    # a doubled mark keeps the real one
    assert opened('<p class="lead">""İnsanın fıtratı"</p>') == ('<p class="lead">"İnsanın fıtratı"</p>', 1)
    # other opening quotations stay
    assert opened('<p class="lead">"Hayat faaliyettir."</p>') == (
        '<p class="lead">"Hayat faaliyettir."</p>',
        0,
    )


def test_author_variants():
    f = Fixes(FIXES)
    for name in ("Vitalii İvanaoviç Şeremet", "Vitalii İvanoviç Şeremet"):
        assert f.fix_author(name)[0] == "Vitaliy İ. Şeremet"
    # spacing and accents don't matter; the reason says which decision applied
    new, reason = f.fix_author("M.Karlıdağ")
    assert new == "Mustafa Karlıdağ" and reason.startswith("A12")
    assert f.fix_author("Zülfe Eyles")[0] == "Zülfe Eyleş"
    # the name to show needs no change
    assert f.fix_author("Safvet Senih") == ("Safvet Senih", None)
    # kept apart (section C): the initial fits two people
    for name in ("S. Aydın", "Selim Aydın", "M. Ramazanoğlu", "Servet Senîh"):
        assert f.fix_author(name) == (name, None)


def test_author_variants_must_be_unambiguous():
    with pytest.raises(ValueError, match="twice"):
        author_names({"A B": {"names": ["C B"], "reason": ""}, "D B": {"names": ["C. B"], "reason": ""}})
    with pytest.raises(ValueError, match="twice"):  # a shown name that another entry renames
        author_names({"A B": {"names": ["D B"], "reason": ""}, "D B": {"names": ["E B"], "reason": ""}})
