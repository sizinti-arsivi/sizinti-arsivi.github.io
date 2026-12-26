# Sızıntı Arşivi

A static website archive of **Sızıntı dergisi** (1979–2016): every issue, article, image, author and category, with full-text search.

## Folders

| Folder | What it's for |
|---|---|
| `specs/` | Scope and design: `BRD.md` (what and why), `HLD.md` (architecture), `TECH-SPEC.md` (technologies and formats) |
| `notes/` | Findings and decisions: the source data and its problems, title corrections |
| `tasks/` | Work plan as stories and tasks; finished ones in `tasks/done/` |
| `sources/` | Original CDs and EPUBs. The files themselves are not in git; `sources/README.md` lists them with checksums |
| `pipeline/` | Python tool that turns the sources into `content/` |
| `content/` | The archive itself: articles as Markdown, indexes as JSON, images as WebP |
| `site/` | SvelteKit app that builds the static website from `content/` |
| `docs/` | How-tos: build, deploy, add a source, hand over the project |

## Status

Pilot: issue 252 (Ocak 2000) end to end. See `tasks/`.
