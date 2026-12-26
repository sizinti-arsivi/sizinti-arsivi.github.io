### Task: Apply fixes

**Status**
- [x] Done

**Story**
- 01-IMPORT.md

**Dependencies**
- 01-IMPORT-01-read_cd.md

**Goal**
- Apply the metadata corrections in `pipeline/fixes.yaml`.

**Done When**
- [x] `fixes.yaml` holds every decision from `notes/title-typos.md` and the data problems in `notes/sources.md` (522 → 252, unknown author IDs → `bilinmiyor`, missing category IDs, stray top-level categories, duplicate "Damlalar", record 571 dropped), each with a reason
- [x] For 252: the Ölçü (ID 5368) joins the issue, and the four title typos are corrected
- [x] Tests cover each kind of fix
