# Story: SETUP

## User Type
Maintainer

## What This Delivers
The workspace becomes a git repository with an empty pipeline and an empty site that both run.

## Acceptance Criteria
- [x] Git repository initialised in the workspace; `.gitignore` covers sources, dependencies and build output
- [x] `uv run sizinti-import --help` works in `pipeline/`
- [x] `npm run build` in `site/` produces a static `site/build/`
- [x] `README.md` explains the folder layout

## Related Requirements
- TECH-SPEC: Repository layout, Build & Package
- BRD: guiding principle "Transferable"

## Tasks
- `00-SETUP-01-init_repo.md`: Init repository
- `00-SETUP-02-pipeline_skeleton.md`: Pipeline skeleton
- `00-SETUP-03-site_skeleton.md`: Site skeleton
