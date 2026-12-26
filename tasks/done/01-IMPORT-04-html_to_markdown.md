### Task: HTML to Markdown

**Status**
- [x] Done

**Story**
- 01-IMPORT.md

**Dependencies**
- 01-IMPORT-01-read_cd.md

**Goal**
- Convert article HTML to Markdown following the mapping in TECH-SPEC.

**Done When**
- [x] Handles `<br>`/`<p>`, `<b>`/`<i>`, `<img>` (align → class, width ≥ 600 → `.wide`), `<center>` → `::: center`, `<sup>`/`<sub>`/`<table>` kept as HTML; `<font>`, `<span>`, `style`, `mso-*` and `&shy;` dropped
- [x] Unit tests use real snippets from issue 252, including the image-only poems (3844 "Sır Burcu", 3847 "Ümit: Bir Bahar İklimi")
- [x] Output for all 16 articles contains no HTML except the allowed tags
