### Task: EPUB-only import

**Status**
- [x] Done

**Story**
- 09-ROLLOUT_EPUB.md

**Dependencies**
- 09-ROLLOUT_EPUB-01-survey.md

**Goal**
- Import an issue from its EPUB alone, with the same reports, fixes and print checks as the CD issues.

**Done When**
- [x] Importer split into a CD and an EPUB gather step with one shared writer; CD output byte-identical
- [x] Header lines parsed by structure
- [x] Categories pruned like authors
- [x] to-recover: one row per EPUB-only issue for pages, covers, Ölçü, images
- [x] Site: issue page without covers or page numbers, no-cover frames on the volume and home pages
- [x] Tests pass (79)
