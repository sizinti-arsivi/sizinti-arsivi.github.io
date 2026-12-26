# Story: SEARCH

## User Type
Reader

## What This Delivers
Full-text search over all imported articles, in Turkish, with filters, and no server.

## Acceptance Criteria
- [x] `/ara` searches the full text of all imported articles; Turkish suffixes are handled
- [x] Results can be filtered by year, category and author
- [x] The index is built with the site; no server

## Related Requirements
- BRD 3.2: "Reader can search all article text…"
- TECH-SPEC: Build & Package (Pagefind)

## Tasks
- `06-SEARCH-01-pagefind_index.md`: Search index
- `06-SEARCH-02-search_page.md`: Search page
- `06-SEARCH-03-turkish_check.md`: Turkish search check
