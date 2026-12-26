### Task: Pipeline skeleton

**Status**
- [x] Done

**Story**
- 00-SETUP.md

**Dependencies**
- 00-SETUP-01-init_repo.md

**Goal**
- Create the Python pipeline project with a CLI entry point and test setup.

**Done When**
- [x] `pipeline/pyproject.toml` (uv, Python 3.12) with the dependencies listed in TECH-SPEC
- [x] `uv run sizinti-import --issue 252 --dry-run` prints which issue and sources it would use
- [x] `uv run pytest` runs one passing test; `uv run ruff check` passes
