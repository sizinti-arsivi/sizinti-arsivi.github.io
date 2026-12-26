### Task: GitHub organization (project owner)

**Status**
- [x] Done

**Story**
- 07-DEPLOY.md

**Dependencies**
- 00-SETUP-01-init_repo.md

**Goal**
- Create the project's home on GitHub. This needs the project owner's GitHub account.

**Done When**
- [x] Organization `sizinti-arsivi` created, with the project owner as admin
- [x] Public repository `sizinti-arsivi.github.io`; local repository pushed
- [x] Private repository `sources` with a release holding the 13 archives; checksums match `sources/manifest.json`

**Notes**
- Organization `sizinti-arsivi` (created by the project owner); public `sizinti-arsivi.github.io`, private `sources` with release `v1` (13 archives; sizes match `sources/manifest.json`).
- Pushed over HTTPS with the GitHub CLI (credential helper set for this repository only). History squashed to one commit before the first push, authored as `sizinti-arsivi` with a GitHub noreply address, so no personal names or e-mail addresses are public.
