# Story: DEPLOY

## User Type
Maintainer

## What This Delivers
The pilot live on GitHub Pages with automated deploys and first how-to docs, then reviewed.

## Acceptance Criteria
- [x] Pilot live at https://sizinti-arsivi.github.io/, built and deployed by GitHub Actions on every push to `main`
- [x] The build fails if any internal link or image is broken
- [x] `docs/` explains build, deploy, adding a source and handover (first versions)
- [x] Pilot reviewed; decision on rolling out to 1979–2003 recorded

## Related Requirements
- BRD: guiding principle "Transferable", delivery approach
- TECH-SPEC: Deployment/Distribution

## Tasks
- `07-DEPLOY-01-github_org.md`: GitHub organization (project owner) (done)
- `07-DEPLOY-02-link_check.md`: Link check (done early, with 05-BROWSE)
- `07-DEPLOY-03-actions_deploy.md`: Automated deploy (done)
- `07-DEPLOY-04-docs.md`: How-to docs (done)
- `07-DEPLOY-05-pilot_review.md`: Pilot review
