### Task: Import issues 301–449

**Status**
- [x] Done

**Story**
- 09-ROLLOUT_EPUB.md

**Dependencies**
- 09-ROLLOUT_EPUB-03-pilot.md

**Goal**
- Import every EPUB-only issue, build, check and deploy.

**Done When**
- [x] `uv run sizinti-import --issue 301-449` completes (56 s: 149 issues, 2,061 articles, 1,559 images, 0 warnings); reports reviewed
- [x] Site builds, link check passes, size noted (all 449 issues: 73 s, 668 MB, 8,813 pages, 6,920 indexed)
- [x] Deployed after approval (2026-12-26)
