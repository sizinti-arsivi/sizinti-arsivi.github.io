# Story: ROLLOUT_EPUB

## User Type
Reader

## What This Delivers
The issues that exist only in the EPUBs: issues 301–449 (February 2004 – June 2016).

## Acceptance Criteria
- [x] The pipeline imports an issue from the EPUB alone: article text, images, authors, sections, glosses
- [x] Issues without page numbers list their articles in EPUB order; issues without covers show a placeholder
- [ ] A pilot EPUB issue reviewed by the project owner, then issues 301–449 imported
- [ ] Deployed after the project owner's approval

## Related Requirements
- BRD: delivery approach, step 3
- TECH-SPEC: Sources and merging (2004–2016: the EPUB is the only source)
- notes/sources.md: Yumpu scans may supply covers and page numbers later

## Tasks
- `09-ROLLOUT_EPUB-01-survey.md`: Survey the 2004–2016 EPUBs
- `09-ROLLOUT_EPUB-02-pipeline.md`: EPUB-only import
- `09-ROLLOUT_EPUB-03-pilot.md`: Pilot: issue 388 (Mayıs 2011)
- `09-ROLLOUT_EPUB-04-import.md`: Import issues 301–449
