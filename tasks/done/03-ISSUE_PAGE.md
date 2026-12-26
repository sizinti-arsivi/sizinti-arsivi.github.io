# Story: ISSUE_PAGE

## User Type
Reader

## What This Delivers
The issue page for issue 252: covers, Ölçü and the contents in printed page order.

## Acceptance Criteria
- [x] `/sayi/252` shows the front and back covers (full size on tap), and the contents in printed page order with page numbers, authors and categories
- [x] Ölçü appears as its own block next to the covers
- [x] Works on phone and desktop in the chosen design, and reads fine without JavaScript

## Related Requirements
- BRD 3.2: "Reader can open an issue…"
- BRD decisions: Ölçü, page numbers
- TECH-SPEC: Site, URL scheme

## Tasks
- `03-ISSUE_PAGE-01-content_loader.md`: Content loader
- `03-ISSUE_PAGE-02-issue_route.md`: Issue page
- `03-ISSUE_PAGE-03-olcu_block.md`: Ölçü block
