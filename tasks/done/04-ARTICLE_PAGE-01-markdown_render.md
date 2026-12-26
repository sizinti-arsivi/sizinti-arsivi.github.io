### Task: Markdown rendering

**Status**
- [x] Done

**Story**
- 04-ARTICLE_PAGE.md

**Dependencies**
- 03-ISSUE_PAGE-01-content_loader.md

**Goal**
- Render article Markdown with the agreed extensions.

**Done When**
- [x] `markdown-it` with `markdown-it-attrs` and `markdown-it-container` configured
- [x] Image classes (`.left`, `.right`, `.center`, `.wide`) and `::: center` styled
- [x] Output matches the side-by-side review page from 01-IMPORT-07

**Notes**
- Built during 02-DESIGN: `site/src/lib/server/markdown.ts`. The opening banner is taken out of the body so each design can place it; an image-only article (e.g. "Sır Burcu") keeps its image in the body.
- Image classes are styled per design in the `/tasarim` pages; the final styles come with the chosen design.
