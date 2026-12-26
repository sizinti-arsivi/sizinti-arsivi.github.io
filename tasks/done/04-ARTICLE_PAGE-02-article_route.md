### Task: Article page

**Status**
- [x] Done

**Story**
- 04-ARTICLE_PAGE.md

**Dependencies**
- 04-ARTICLE_PAGE-01-markdown_render.md
- 02-DESIGN-04-choose.md

**Goal**
- Build the article page.

**Done When**
- [x] `/sayi/[no]/[slug]` prerendered for all 16 articles
- [x] Header: title, author link (or "Yazarı bilinmiyor"), byline note ("Dergide 'Sızıntı' imzasıyla yayımlandı"), category link, "Sayı 252 · Ocak 2000 · s. 16"
- [x] Previous and next by page order; link back to the issue

**Notes**
- `site/src/routes/sayi/[no]/[slug]/`: opening banner, section label, title, author with academic title, byline note, page range, body, reprint note, previous/next (the Ölçü page links back to the issue instead).
