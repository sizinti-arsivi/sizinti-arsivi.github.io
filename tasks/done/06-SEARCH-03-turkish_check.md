### Task: Turkish search check

**Status**
- [x] Done

**Story**
- 06-SEARCH.md

**Dependencies**
- 06-SEARCH-02-search_page.md

**Goal**
- Verify search works well for Turkish.

**Done When**
- [x] Tested and noted: "böbrek" finds "Ben Hasan'ın Böbreğiyim"; "düşman" finds "Evdeki Sinsi Düşmanlar"; dotted and dotless i ("ısı", "İnsan"); circumflex ("ahlâk" / "ahlak")
- [x] Problems fixed, or noted for the rollout

**Notes**
- Checked in headless Chromium (queries typed into the page):
  - böbrek → Böbreğiyim; düşman → Düşmanlar
  - insan = İnsan = INSAN; ahlâk = ahlak; sükût = sukut
  - Pagefind already ignores the marks on ç ğ ö ş ü â î û ("bobrek" = "böbrek")
- Problems found and fixed:
  - Pagefind treats ı as its own letter and lowercases I to i, so "isik" didn't find "ışık", and "Işıklar" was indexed as "işıklar".
  - The project owner chose option 3c: each article page carries a hidden ASCII copy of its text. The query is searched as typed and in ASCII (lowercased the Turkish way only if it contains Turkish letters).
  - The excerpt is always rebuilt from the original text around the best match. A match in the copy is mapped back to the same occurrence in the original, so excerpts are always in proper Turkish.
- Results now: isik → "…bir ışık anne…"; Isiklar → "Ölçü veya Yoldaki Işıklar" first; yildiz → yıldızların; kisa → Kısa.
- Known: Pagefind's Turkish stemming sometimes matches loosely related words (e.g. "sikinti" → "şikâyet").
