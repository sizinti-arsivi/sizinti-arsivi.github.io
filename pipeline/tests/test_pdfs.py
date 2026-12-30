from sizinti.importer import _epub_covers, _printed_pdfs


def test_printed_pdfs(tmp_path):
    path = tmp_path / "printed-pdfs.csv"
    assert _printed_pdfs(path) == {}  # no list, no PDFs
    path = tmp_path / "list.csv"
    path.write_text(
        "issue,file,bytes,pages,sha256,found_at\n400,sizinti-400-mayis-2012.pdf,8113093,52,abc,http://x\n"
    )
    assert _printed_pdfs(path) == {400: {"file": "sizinti-400-mayis-2012.pdf", "bytes": 8113093, "pages": 52}}


def test_epub_covers_prefer_the_pdf(tmp_path):
    sources = tmp_path / "extracted"
    found, pdf = sources / "covers-found", sources / "covers-pdf"
    found.mkdir(parents=True)
    pdf.mkdir()
    (tmp_path / "covers-found.csv").write_text(
        "issue,side,note,found_at\n416,back,no-text,http://x\n421,front,,http://x\n"
    )
    assert _epub_covers(416, sources, tmp_path) == (
        (None, None),
        (None, None),
    )  # listed, but the image isn't here
    back, front, unlisted = found / "416-back.png", found / "421-front.png", found / "421-back.png"
    for path in (back, front, unlisted):
        path.touch()
    assert _epub_covers(416, sources, tmp_path) == ((None, back), (None, "no-text"))
    assert _epub_covers(421, sources, tmp_path) == ((front, None), (None, None))
    better = pdf / "416-back.png"
    better.touch()
    assert _epub_covers(416, sources, tmp_path) == ((None, better), (None, None))
