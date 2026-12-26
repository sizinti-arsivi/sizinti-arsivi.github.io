import re
import unicodedata

_TR = str.maketrans(
    {"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u"}
)


def turkish_lower(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


def slugify(text: str) -> str:
    """Turkish-aware URL slug: "Ben Hasan'ın Böbreğiyim" → "ben-hasanin-bobregiyim"."""
    s = turkish_lower(text).translate(_TR)
    s = re.sub(r"['’`´]", "", s)  # apostrophes join the suffix: Hasan'ın → hasanin
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def match_key(text: str) -> str:
    """Loose key for matching titles across sources: lowercase letters and digits only."""
    return re.sub(r"[\W_]+", "", turkish_lower(text))


def unique(slug: str, taken: set[str]) -> str:
    """Add -2, -3… when a slug is already used."""
    if slug not in taken:
        return slug
    n = 2
    while f"{slug}-{n}" in taken:
        n += 1
    return f"{slug}-{n}"
