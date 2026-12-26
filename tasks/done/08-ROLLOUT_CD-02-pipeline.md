### Task: Pipeline fixes and batch import

**Status**
- [x] Done

**Story**
- 08-ROLLOUT_CD.md

**Dependencies**
- 08-ROLLOUT_CD-01-survey.md

**Goal**
- Make the pipeline handle all CDs and import ranges of issues.

**Done When**
- [x] Image lookup tolerates repeated slashes and zero-padded folders
- [x] `<style>`/`<script>` dropped; words in angle brackets kept as text and reported; Word's namespaced tags unwrapped silently
- [x] Category moves apply to every CD
- [x] `--issue 1-300` imports a range, reading each CD and EPUB once
- [x] Tests pass (66); issue 252 output unchanged
