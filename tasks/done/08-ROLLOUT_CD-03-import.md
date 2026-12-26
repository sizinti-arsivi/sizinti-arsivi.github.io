### Task: Import issues 1–300

**Status**
- [x] Done

**Story**
- 08-ROLLOUT_CD.md

**Dependencies**
- 08-ROLLOUT_CD-02-pipeline.md

**Goal**
- Import every issue from the CDs.

**Done When**
- [x] `uv run sizinti-import --issue 1-300` completes (7m 43s: 300 issues, 4,866 articles, 10,654 images)
- [x] Reports reviewed for new kinds of warnings (garbled tags restored; author "." treated as no author; unused authors pruned from the index)
