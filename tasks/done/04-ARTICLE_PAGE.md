# Story: ARTICLE_PAGE

## User Type
Reader

## What This Delivers
Article pages for all 16 articles of issue 252, with text and images as in the original.

## Acceptance Criteria
- [x] `/sayi/252/<slug>` for all 16 articles: title, author (with printed byline note where set), category, issue, month and year, page
- [x] Text and images render as in the original: line breaks kept, images floated, wide or centered, image-only poems shown
- [x] Previous and next article in the issue, and a link back to the issue

## Related Requirements
- BRD 3.2: "Reader can read an article…", "…next or previous article…"
- BRD decisions: Authors
- TECH-SPEC: Article body format

## Tasks
- `04-ARTICLE_PAGE-01-markdown_render.md`: Markdown rendering
- `04-ARTICLE_PAGE-02-article_route.md`: Article page
- `04-ARTICLE_PAGE-03-edge_cases.md`: Edge cases
