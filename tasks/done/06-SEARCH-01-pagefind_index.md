### Task: Search index

**Status**
- [x] Done

**Story**
- 06-SEARCH.md

**Dependencies**
- 04-ARTICLE_PAGE-02-article_route.md

**Goal**
- Index the article pages at build time.

**Done When**
- [x] Pagefind runs after `vite build` on `site/build/` as part of `npm run build`
- [x] Only article bodies indexed (`data-pagefind-body`), with title and issue as metadata
- [x] Filters for year, category and author

**Notes**
- `npm run build` = `vite build && pagefind --site build`. Language detected: tr (Pagefind's Turkish stemming).
- Indexed: article pages only (`data-pagefind-body`): title, kicker, author, text; breadcrumb, opening banner, byline note, page range and pager are `data-pagefind-ignore`.
- Meta: title, issue, author, pages. Filters: yil, kategori, bolum, yazar. Sort: sayi.
- Each article also carries a hidden ASCII copy of its text after a "⸻" marker, weight 0.1 (see 06-SEARCH-03).
