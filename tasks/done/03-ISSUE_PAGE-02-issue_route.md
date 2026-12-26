### Task: Issue page

**Status**
- [x] Done

**Story**
- 03-ISSUE_PAGE.md

**Dependencies**
- 03-ISSUE_PAGE-01-content_loader.md
- 02-DESIGN-04-choose.md

**Goal**
- Build the issue page.

**Done When**
- [x] `/sayi/[no]` prerendered for 252
- [x] Covers shown from thumbnails, full size on tap
- [x] Contents in page order (page, title, author, category), each linking to the article
- [x] Heading shows month and year, volume and issue number

**Notes**
- `site/src/routes/sayi/[no]/`, from design A: covers (thumbnails, popup with ×/Esc/outside click), contents in page order with page ranges, author and section, linking to the articles.
- Checked in headless Chromium at 390 px and 1280 px, light and dark (`tools/shots.py`).
