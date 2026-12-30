from sizinti.importer import _pdf_cover, _printed_pdfs


def test_printed_pdfs(tmp_path):
    path = tmp_path / "printed-pdfs.csv"
    assert _printed_pdfs(path) == {}  # no list, no PDFs
    path = tmp_path / "list.csv"
    path.write_text(
        "issue,file,bytes,pages,sha256,found_at\n400,sizinti-400-mayis-2012.pdf,8113093,52,abc,http://x\n"
    )
    assert _printed_pdfs(path) == {400: {"file": "sizinti-400-mayis-2012.pdf", "bytes": 8113093, "pages": 52}}


def test_pdf_cover(tmp_path):
    assert _pdf_cover(400, "back", tmp_path) is None  # no PDF, no cover
    path = tmp_path / "covers-pdf" / "400-back.png"
    path.parent.mkdir()
    path.touch()
    assert _pdf_cover(400, "back", tmp_path) == path
    assert _pdf_cover(400, "front", tmp_path) is None
    assert _pdf_cover(401, "back", tmp_path) is None
