### Task: Edge cases

**Status**
- [x] Done

**Story**
- 04-ARTICLE_PAGE.md

**Dependencies**
- 04-ARTICLE_PAGE-02-article_route.md

**Goal**
- Check the hardest articles on phone and desktop.

**Done When**
- [x] Checked at 375 px and 1280 px: the image-only poems ("Sır Burcu", "Ümit: Bir Bahar İklimi"), the most image-heavy article ("Haydi Omuzlayalım! Kürek Kemiği", 7 images), the Ölçü page, and the corrected titles
- [x] Problems found are fixed

**Notes**
- Checked with screenshots at 390 px and 1280 px: Sır Burcu (image-only poem), Haydi Omuzlayalım! Kürek Kemiği (7 images incl. a table scan), SAMT (inline Arabic, repeated bold title), the Ölçü page, the corrected titles.
- Fixed:
  - drop cap moved to the first real paragraph (class `lead` set by the renderer, skipping short bold lines like "**SAMT**"), sunk exactly two lines with `initial-letter: 2`
  - scans blend into the paper tone in light mode (`mix-blend-mode: multiply`)
  - category not repeated when it equals the section; all-caps names shown in title case
  - left-aligned text on phones (justified gave big word gaps)
  - masthead row gap so the drip doesn't touch the wrapped tagline
  - home page classes that clashed with daisyUI (then daisyUI was removed)
