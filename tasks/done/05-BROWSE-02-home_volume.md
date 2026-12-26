### Task: Home and volume pages

**Status**
- [x] Done

**Story**
- 05-BROWSE.md

**Dependencies**
- 05-BROWSE-01-layout.md
- 03-ISSUE_PAGE-01-content_loader.md

**Goal**
- Browse by volume through cover grids.

**Done When**
- [x] `/` lists volumes with a cover each (pilot: cilt 21)
- [x] `/cilt/21` shows its 12 issues with month and number; 252 with its cover and link, the others as placeholders

**Notes**
- Home: "Arşivdeki sayılar" (imported issues as covers) first, then all 38 volumes; volumes without content are dashed placeholders.
- `/cilt/[no]/` only for volumes with content: 12 issues, imported ones with cover and link, the rest placeholders marked "henüz yüklenmedi".
