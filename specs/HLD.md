# High-Level Design: Sızıntı Archive

## Application Type
A static website (every page generated ahead of time), plus a command-line pipeline that turns source CDs into the site's content.

## System Components
- **Pipeline** (run by a maintainer on their own machine): reads a source CD (Access database + image folders) and a corrections file, and writes the archive content.
- **Content** (files in the repository): the archive itself. Issues, articles, authors and categories as text files, images as optimized WebP. It doesn't depend on the site, so any future site or tool can be built from it.
- **Site generator**: builds every page (volumes, issues, articles, authors, categories, search) as static HTML from the content.
- **Search index**: generated from the built pages at build time and queried in the reader's browser.
- **Hosting**: static file hosting on a CDN.
- Backend: none. Database: none at runtime.
- **Recordings**: MP3 files in separate repositories of the organization (`ses-1`, `ses-2`…), each a small static site of its own on the same address, so they don't count towards this site's size.

## Communication Patterns
- Browser ↔ host: plain HTTPS requests for HTML, CSS, images and search index files.
- Search: runs entirely in the browser, loading small index chunks on demand.
- External services: none at runtime. A few articles link to their reading on SoundCloud.

## Data Flow
- Source CD (`sizinti.mdb` + `resimler/`) + `fixes.yaml` → **pipeline** → `content/` (committed to git)
- `content/` → **site build** → HTML pages + copied images → **search indexing** → deployable folder
- Push to `main` → automated build → hosting

Transformations in the pipeline:
- Article HTML → clean Markdown. Text unchanged, line breaks kept (poems), images left in place.
- Metadata corrections applied from `fixes.yaml` (issue numbers, unknown authors, missing categories, duplicates, titles). The original text is never edited, except to put back letters destroyed by a broken encoding (`damaged_letters`, approved case by case).
- Images → WebP at reading size plus thumbnails. Covers kept per issue.
- Slugs generated for issues, articles, authors and categories. Once published, they never change.

## Authentication & Authorization
- Readers: no accounts; everything is public.
- Maintainers: members of the GitHub organization that owns the repository. Write access = can change content and deploy.

## Deployment Model
- Static files served by GitHub Pages (CDN), built and deployed by GitHub Actions on every push to `main`.
- Custom domain pointed at GitHub Pages.
- Handover = add the new owner to the GitHub organization and the domain account, then step back. Nothing else holds state.
