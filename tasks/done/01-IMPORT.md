# Story: IMPORT

## User Type
Maintainer

## What This Delivers
Running the pipeline for issue 252 produces that issue's complete content files from the CD and the EPUB.

## Acceptance Criteria
- [x] `uv run sizinti-import --issue 252` writes `content/issues/252/` (`issue.json` and one `.md` per article, Ölçü included), `content/images/252/`, and `authors.json`, `categories.json`, `volumes.json`
- [x] Every decided fix that affects issue 252 is applied (522 → 252, four title typos) and listed in the report
- [x] Authors, sections and printed bylines are merged from the EPUB, each with its source recorded
- [x] Every article reads the same as the original, checked side by side
- [x] Running it twice gives identical output

## Related Requirements
- BRD 3.2: maintainer stories
- TECH-SPEC: Sources and merging, Pipeline, Article front matter, Article body format
- notes/title-typos.md, notes/sources.md

## Tasks
- `01-IMPORT-01-read_cd.md`: Read CD data
- `01-IMPORT-02-apply_fixes.md`: Apply fixes
- `01-IMPORT-03-epub_merge.md`: Merge EPUB data
- `01-IMPORT-04-html_to_markdown.md`: HTML to Markdown
- `01-IMPORT-05-images.md`: Convert images
- `01-IMPORT-06-write_content.md`: Write content files
- `01-IMPORT-07-side_by_side.md`: Side-by-side review
