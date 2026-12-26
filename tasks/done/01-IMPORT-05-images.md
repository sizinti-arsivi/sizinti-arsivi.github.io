### Task: Convert images

**Status**
- [x] Done

**Story**
- 01-IMPORT.md

**Dependencies**
- 01-IMPORT-04-html_to_markdown.md

**Goal**
- Convert issue 252's images and covers to WebP and point the Markdown at them.

**Done When**
- [x] Every referenced image (path matched case-insensitively) written as `<slug>-<n>.webp` (max 1600 px wide) plus a 400 px `-tn` thumbnail
- [x] Covers written as `cover-front.webp` and `cover-back.webp`
- [x] Markdown image references use the new names; missing images listed in the report
