# Story: ROLLOUT_CD

## User Type
Reader

## What This Delivers
Every issue from the CDs on the site: volumes 1–25, issues 1–300 (February 1979 – January 2004), with the same treatment as the pilot.

## Acceptance Criteria
- [ ] Issues 1–300 imported; each has a report in `content/reports/`
- [ ] Data problems of volumes 1–20 surveyed and decided by the project owner (`notes/title-typos-1979-1999.md`)
- [ ] Decisions applied through `pipeline/fixes.yaml` and re-imported
- [ ] The site builds and passes the link check at full size; size and build time noted
- [ ] Deployed after the project owner's approval

## Related Requirements
- BRD: delivery approach, step 2
- notes/sources.md

## Tasks
- `08-ROLLOUT_CD-01-survey.md`: Survey the other CDs
- `08-ROLLOUT_CD-02-pipeline.md`: Pipeline fixes and batch import
- `08-ROLLOUT_CD-03-import.md`: Import issues 1–300
- `08-ROLLOUT_CD-04-decisions.md`: Data decisions for volumes 1–20
- `08-ROLLOUT_CD-05-site_scale.md`: Build, check and deploy at full size
