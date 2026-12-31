# Sızıntı Arşivi

A static website archive of **Sızıntı dergisi** (1979–2016): every issue, article, image, author and category, with full-text search.

## Folders

| Folder | What it's for |
|---|---|
| `sources/` | Lists of the original CDs, EPUBs, PDFs and recordings, with checksums, and the scripts that prepare them. The files themselves are not in git (`sources/README.md`) |
| `pipeline/` | Python tool that turns the sources into `content/` |
| `content/` | The archive itself: articles as Markdown, indexes as JSON, images as WebP |
| `site/` | SvelteKit app that builds the static website from `content/` |
| `docs/` | How-tos: build, deploy, add a source, hand over the project |

## Notes and specs

Files here mention `specs/` (scope and design) and `notes/` (findings and decisions about the data). Those are in the private repository `sizinti-arsivi/workspace`, in its folder `sizinti/`.

## Status

All 449 issues are in. The site is open to search engines (`docs/deploy.md`).

## Rights

Yazıların hakları yazarlarına ve hak sahiplerine aittir. Bu, kâr amacı gütmeyen gönüllü bir arşivdir.

The rights to the articles belong to their authors and rights holders. This is a non-profit archive made by volunteers.
