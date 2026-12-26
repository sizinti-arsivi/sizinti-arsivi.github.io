### Task: Content loader

**Status**
- [x] Done

**Story**
- 03-ISSUE_PAGE.md

**Dependencies**
- 00-SETUP-03-site_skeleton.md
- 01-IMPORT-06-write_content.md

**Goal**
- Load `content/` at build time into typed data.

**Done When**
- [x] A `lib` module exposes issues, articles, authors and categories from `../content` via `import.meta.glob`
- [x] Types for issue and article front matter
- [x] The build fails with a clear message on malformed content

**Notes**
- Built during 02-DESIGN, because the design pages use real content: `site/src/lib/server/content.ts` (+ `types.ts`, `pages.ts`). Server-only, so content code never reaches the browser.
