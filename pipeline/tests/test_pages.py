from sizinti.pages import format_pages, page_ends


def test_page_ends_issue_252():
    # printed start pages of issue 252 in contents order, plus the Ölçü (no page)
    starts = [2, 7, 8, 12, 16, 20, 23, 24, 26, 30, 32, 35, 36, 40, 42, None]
    ends = [6, 7, 11, 15, 19, 22, 23, 25, 29, 31, 34, 35, 39, 41, None, None]
    assert page_ends(starts) == ends


def test_shared_start_page_and_order():
    # two articles starting on the same page both end before the next one
    assert page_ends([36, 36, 37]) == [36, 36, None]
    assert page_ends([10, 2]) == [None, 9]


def test_format_pages():
    assert format_pages(2, 6) == "s. 2–6"
    assert format_pages(7, 7) == "s. 7"
    assert format_pages(42, None) == "s. 42"
    assert format_pages(None, None) is None
