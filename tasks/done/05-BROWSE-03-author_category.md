### Task: Author and category pages

**Status**
- [x] Done

**Story**
- 05-BROWSE.md

**Dependencies**
- 03-ISSUE_PAGE-01-content_loader.md

**Goal**
- List articles by author and by category.

**Done When**
- [x] `/yazar/[slug]` for every author in `content/`, including `bilinmiyor`
- [x] `/konu/[slug]` for every category
- [x] Each lists its articles with issue and date; article pages link to them

**Notes**
- `/yazar/` and `/konu/` indexes (Turkish alphabetical order, article counts), `/yazar/[slug]/` and `/konu/[slug]/` with a shared `ArticleList`.
- `/yazar/bilinmiyor/` is generated as soon as an imported issue has articles with unknown authors (none in 252).
- Article pages link the author and the category.
