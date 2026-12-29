import re
from pathlib import Path

import pytest

from sizinti.cd import Cd
from sizinti.fixes import Fixes
from sizinti.markdown import html_to_markdown

SRC = Path(__file__).resolve().parents[2] / "sources" / "extracted"


def fake(src):
    if "missing" in src:
        return None
    return (Path(src.replace("\\", "/")).stem.lower() + ".webp", 300, 100)


def md(html):
    return html_to_markdown(html, fake).markdown


def test_paragraphs_and_entities():
    assert md('<p style="text-indent: 35px">A &quot;b&quot; c</p><p>&nbsp;</p><p>D</p>') == 'A "b" c\n\nD\n'


def test_br_lines_and_paragraphs():
    # single <br> = line break (poems), double <br> = new paragraph
    assert (
        md("Bir an bile<br>görmek için<br><br>İkinci kıta") == "Bir an bile\\\ngörmek için\n\nİkinci kıta\n"
    )


def test_separator_becomes_thematic_break():
    assert md("a<br><br>* * *<br><br>b") == "a\n\n* * *\n\nb\n"


def test_bold_italic_whitespace():
    assert md("<b> BİRİ VARDIR </b>") == "**BİRİ VARDIR**\n"
    assert md("x <i>y</i>z") == "x *y*z\n"
    assert md('<p><b><font size="4">SAMT</font></b></p>') == "**SAMT**\n"


def test_escaping():
    assert md("2*3 = _6_ [not a link]") == "2\\*3 = \\_6\\_ \\[not a link\\]\n"
    assert md("1999. yılında") == "1999\\. yılında\n"
    assert md("# not a heading") == "\\# not a heading\n"


def test_pseudo_tags_kept_as_text():
    # the source has words in angle brackets; read as tags they would vanish
    r = html_to_markdown("Bütün <yaratılmışlar> ve <işığa> doğru", fake)
    assert r.markdown == "Bütün \\<yaratılmışlar> ve \\<işığa> doğru\n"
    assert r.warnings == ["kept as text: <yaratılmışlar>", "kept as text: <işığa>"]


def test_garbled_footnote_and_gloss_tags_restored():
    # cd-21-25 poems: <±Ñ ±Ò="gloss">word<±Ğ>1</±Ğ></±Ñ>, sometimes closed with </±Ò>
    src = 'Yazı <±Ñ ±Ò="Meyveli">beherlidir<±Ğ>1</±Ğ></±Ò>, kışı<±Î>sonra'
    r = html_to_markdown(src, fake)
    assert r.markdown == 'Yazı <abbr title="Meyveli">beherlidir<sup>1</sup></abbr>, kışı\\\nsonra\n'
    assert r.warnings == []


def test_word_processing_instruction_dropped():
    src = 'noktalanır.<?xml:namespace prefix = o ns = "urn:schemas-microsoft-com:office:office" /><o:p></o:p>'
    assert html_to_markdown(src, fake).markdown == "noktalanır.\n"


def test_word_tags_unwrapped_and_style_dropped():
    r = html_to_markdown("<st1:place>Ankara</st1:place> ve <style>p{color:red}</style>metin", fake)
    assert r.markdown == "Ankara ve metin\n" and r.warnings == []


def test_unknown_plain_tag_is_kept_as_text_and_reported():
    r = html_to_markdown("a <marquee>b</marquee>", fake)
    assert r.markdown == "a \\<marquee>b\\</marquee>\n" and r.warnings == ["kept as text: <marquee>"]


def test_image_roles():
    out = md(
        '<p><img src="Resimler/21/12/A.jpg" alt="A.jpg"></p>'
        '<p>Söz <img src="r/b.jpg"> devam.</p>'
        '<p><img align="left" src="r/c.jpg">Metin</p>'
        '<p><img width="700" src="r/d.jpg"></p>'
        '<p><img src="r/e.jpg"></p>'
    )
    assert out.splitlines()[0] == "![](a.webp){.opening width=300 height=100}"
    assert "Söz ![](b.webp){.inline width=300 height=100} devam." in out
    assert "![](c.webp){.left width=300 height=100}Metin" in out
    assert "![](d.webp){.wide width=300 height=100}" in out
    assert "![](e.webp){width=300 height=100}" in out


def test_missing_image_reported():
    r = html_to_markdown('<p>x <img src="missing.jpg"></p>', fake)
    assert r.markdown == "x\n" and r.warnings == ["missing image: missing.jpg"]


def test_center_sup_table_link():
    assert md("<center>Ortada</center>") == "::: center\n\nOrtada\n\n:::\n"
    assert md("H<sub>2</sub>O ve x<sup>2</sup>") == "H<sub>2</sub>O ve x<sup>2</sup>\n"
    assert (
        md('<table border="1"><tr><td width="5">a</td></tr></table>')
        == "<table><tr><td>a</td></tr></table>\n"
    )
    assert md('<a href="http://x.org">site</a>') == "[site](http://x.org)\n"


def test_word_markup_dropped():
    html = (
        '<p class="MsoNormal" style="mso-layout-grid-align:none">'
        '<span style="color:red">Metin<o:p></o:p></span></p>'
    )
    assert md(html) == "Metin\n"


needs_src = pytest.mark.skipif(not (SRC / "cd-21-25").exists(), reason="sources not extracted")
ALLOWED_HTML = re.compile(r"</?(sup|sub|table|tr|td|th|tbody|thead)>")


@needs_src
def test_issue_252_converts_cleanly():
    cd = Cd(SRC / "cd-21-25")
    arts, _ = Fixes(Path(__file__).resolve().parents[1] / "fixes.yaml").apply_articles(
        "cd-21-25", cd.articles
    )
    arts = [a for a in arts if a.issue == 252]
    assert len(arts) == 16

    def resolve(src):
        p = cd.find_file(src)
        return (p.stem + ".webp", 1, 1) if p else None

    for a in arts:
        r = html_to_markdown(a.html, resolve)
        assert not r.warnings, (a.id, r.warnings)
        leftover = [t for t in re.findall(r"</?[a-zA-Z][^>]*>", r.markdown) if not ALLOWED_HTML.fullmatch(t)]
        assert not leftover, (a.id, leftover[:3])
        assert r.markdown.strip(), a.id


def test_in_page_links_kept_only_when_the_target_exists():
    src = (
        'metin<a href="#_ftn1" name="_ftnref1">[1]</a> ve<a href="#_ftn2">[2]</a>'
        '<p><a name="_ftn1" href="#_ftnref1">[1]</a> Not.</p>'
    )
    r = html_to_markdown(src, fake)
    assert r.markdown == (
        'metin<a id="_ftnref1"></a>[\\[1\\]](#_ftn1) ve\\[2\\]\n\n'
        '<a id="_ftn1"></a>[\\[1\\]](#_ftnref1) Not.\n'
    )


def test_table_keeps_structure_and_drops_word_markup():
    src = (
        "<table border=1><tr><td><p><o:p></o:p></p></td><td><font size=2><b>378</b></font></td></tr></table>"
    )
    assert (
        html_to_markdown(src, fake).markdown
        == "<table><tr><td><p></p></td><td><b>378</b></td></tr></table>\n"
    )


def test_asp_directive_dropped():
    src = '<%@ Page CodeBehind="x.aspx.cs" Language="c#" %>Metin'
    assert html_to_markdown(src, fake).markdown == "Metin\n"


def test_missing_local_image_reported_without_the_users_folder():
    src = '<img src="file:///C:\\DOCUME~1\\SOMEONE\\LOCALS~1\\Temp\\msohtml1\\01\\clip_image002.jpg">'
    r = html_to_markdown(src, lambda s: None)
    assert r.warnings == ["missing image: (Word temp file on the typist's PC) clip_image002.jpg"]


def test_symbol_font_characters():
    assert "(γ) ile" in md('<p>gama (<font face="Symbol">g</font>) ile</p>')
    assert "α - β - γ teorisi" in md(
        '<p><font face="Symbol">a - b - <font face="Symbol">g</font></font> teorisi</p>'
    )
    assert "3 μm" in md('<p>3 <SPAN style="COLOR: red; FONT-FAMILY: Symbol">m</SPAN>m</p>')
    # the innermost font wins, and Word's hints about fallback fonts are not fonts
    assert "a b" in md('<p><font face="Symbol"><font face="Arial">a b</font></font></p>')
    assert "a b" in md('<p><span style="mso-symbol-font-family: Symbol">a b</span></p>')
