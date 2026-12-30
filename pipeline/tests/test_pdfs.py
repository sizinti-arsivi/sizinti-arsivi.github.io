from sizinti.importer import _printed_pdfs


def test_printed_pdfs(tmp_path):
    path = tmp_path / "printed-pdfs.csv"
    assert _printed_pdfs(path) == {}  # no list, no PDFs
    path = tmp_path / "list.csv"
    path.write_text(
        "issue,file,bytes,pages,sha256,found_at\n400,sizinti-400-mayis-2012.pdf,8113093,52,abc,http://x\n"
    )
    assert _printed_pdfs(path) == {400: {"file": "sizinti-400-mayis-2012.pdf", "bytes": 8113093, "pages": 52}}
