"""Printed page ranges. The source gives only each article's first page; the range ends on the page
before the next article in the printed contents. The last article of an issue has no known end.
"""

from collections.abc import Iterable


def page_ends(starts: list[int | None], others: Iterable[int] = ()) -> list[int | None]:
    """First pages → last pages, in the same order. None where unknown.

    `others` are the first pages of printed sections we don't have, which end the article before them too.
    """
    known = sorted({p for p in starts if p} | set(others))
    out = []
    for p in starts:
        later = [q for q in known if p and q > p]
        out.append(later[0] - 1 if later else None)
    return out


def format_pages(start: int | None, end: int | None) -> str | None:
    """ "s. 2–6", or "s. 36" for one page or an unknown end."""
    if not start:
        return None
    return f"s. {start}–{end}" if end and end > start else f"s. {start}"
