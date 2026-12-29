import pytest

from sizinti.issues import issue


@pytest.mark.parametrize(
    "number, volume, month, year",
    [
        (1, 1, 2, 1979),  # first issue: February 1979
        (12, 1, 1, 1980),  # last of volume 1: January 1980
        (252, 21, 1, 2000),  # the pilot issue
        (277, 24, 2, 2002),
        (325, 28, 2, 2006),  # Yumpu scan: Şubat 2006
        (388, 33, 5, 2011),  # Yumpu scan: Mayıs 2011
        (449, 38, 6, 2016),  # last issue in the EPUBs: Haziran 2016
    ],
)
def test_issue_numbering(number, volume, month, year):
    i = issue(number)
    assert (i.volume, i.month, i.year) == (volume, month, year)


def test_label():
    assert issue(252).label == "Ocak 2000"


def test_rejects_zero():
    with pytest.raises(ValueError):
        issue(0)


def test_issue_range():
    from sizinti.cli import issue_range

    assert issue_range("252") == [252]
    assert issue_range("6,13,301-303") == [6, 13, 301, 302, 303]
