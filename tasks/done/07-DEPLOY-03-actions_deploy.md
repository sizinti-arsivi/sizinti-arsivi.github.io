### Task: Automated deploy

**Status**
- [x] Done

**Story**
- 07-DEPLOY.md

**Dependencies**
- 07-DEPLOY-01-github_org.md
- 07-DEPLOY-02-link_check.md

**Goal**
- Build and deploy the site on every push to `main`.

**Done When**
- [x] `.github/workflows/deploy.yml`: `npm ci` → build → Pagefind → link check → `actions/deploy-pages`
- [x] Pages source set to GitHub Actions
- [x] A push to `main` updates the live site

**Notes**
- `.github/workflows/deploy.yml`: npm ci → type check → build (pages + Pagefind) → link check → upload → deploy-pages. Nothing is published if a step fails.
- `.github/workflows/pipeline-tests.yml`: pipeline tests and lint when `pipeline/` changes. Tests that need the sources skip themselves (57 pass, 6 skip without sources).
- Tested locally: a fresh clone builds (45 pages, 606 links, none broken; 4.6 MB).
- Still to do once the organization exists: set Pages source to GitHub Actions, push, watch the first deploy.
- Pages source set to GitHub Actions (API). First push deployed in 50 s; the site is live at https://sizinti-arsivi.github.io/ (all pages 200, unknown paths 404 with our page, search works).
