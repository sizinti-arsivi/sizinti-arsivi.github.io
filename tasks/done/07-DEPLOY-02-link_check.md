### Task: Link check

**Status**
- [x] Done

**Story**
- 07-DEPLOY.md

**Dependencies**
- 04-ARTICLE_PAGE-02-article_route.md

**Goal**
- Catch broken internal links and images in the build.

**Done When**
- [x] A script checks that every internal `href` and `src` in `site/build/` resolves to a file
- [x] `npm run check:links` runs it and fails with the list of broken links

**Notes**
- `site/scripts/check-links.mjs`, run with `npm run check:links` after a build: 44 pages, 542 internal links, none broken. Tested by deleting an image from a copy of the build: it reports the page and the link and exits 1.
- Links end in `/` via `#lib/href.js` (wraps `resolve()`), so static hosts serve them without a redirect.
