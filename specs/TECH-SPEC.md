# Technical Specification: Sızıntı Archive

## Primary Technologies
- **Core Language(s)**:
  - Python 3.12 for the pipeline, chosen for the maintainer's familiarity and for tools we'll need later (OCR, scraping, Turkish NLP, yt-dlp).
  - TypeScript for the site.
  - The two never call each other. `content/` is the only contract between them.
- **Runtime/Platform**: Python (uv) for the pipeline; Node.js 22 for the site build; any modern browser for readers
- **Main Framework(s)**: SvelteKit 3 + Svelte 5 with `adapter-static` (every page prerendered, `trailingSlash: always` so pages are `/path/index.html` on any host); Tailwind CSS 4 (reset and utilities). Article and page styles are hand-written CSS using the design tokens in `site/src/app.css` (daisyUI and the typography plugin were removed: unused by the chosen design, and their global class names clashed with ours)

## Architecture Components

### Repository layout
```
sizinti/                 repository root = workspace
  specs/ notes/ tasks/   planning (blitz-specs flow)
  docs/                  how-tos: build, deploy, add a source, handover
  sources/               original CDs and EPUBs (gitignored) + README, manifest, extract.py
  pipeline/              Python CLI that turns a source CD into content/
    pyproject.toml
    fixes.yaml           every metadata correction, with a reason
  content/               the archive (pipeline output, committed)
    volumes.json         cilt → year, issue numbers
    authors.json
    categories.json
    issues/252/
      issue.json         number, volume, month, year, covers, article list in page order
      <slug>.md          one article: YAML front matter + Markdown body
    images/252/          WebP images and thumbnails for issue 252
  site/                  SvelteKit app; reads ../content at build time
```

### Sources and merging
Two kinds of source, both under `sources/extracted/` (see `notes/sources.md`):
- **CDs** (`cd-01-05` … `cd-21-25`, issues 1–300): Access DB + images.
- **EPUBs** (`epub-1979-1983` … `epub-2014-2016`, issues 1–449): one XHTML file per article and per issue.

Merge rules:
- **1979–2003: the CD is primary**, for text, page numbers, images, covers and the order of the contents. The EPUB article is matched by issue month and normalized title (990 of 994 matched for volumes 21–25), and adds:
  - the author, where the CD has none or "SIZINTI"; the printed byline is kept in `byline` (decided, see BRD)
  - the section label (BAŞYAZI, KALBİN ZÜMRÜT TEPELERİ…)
  - the republication note ("Bu yazı … yeniden yayımlandı")
  - gloss markers on Ottoman words, stored as a front matter map `glosses: {fâikiyetlerini: faikiyet, …}` (word as written → gloss key). The text comes from the CD, so the EPUB's inline spans aren't copied. Words get marked in the text later, once definitions exist.
- **2004–2016: the EPUB is the only source** (`_gather_epub` in `importer.py`):
  - articles in EPUB order, which is nearly the printed order (three of the nine issues checked in print had two articles swapped); `page: null`, unless the printed issue was read (`printed` in `fixes.yaml`: page numbers, which then set the order, and titles, authors and bylines as printed); covers from the first and last pages of the issue's PDF when there is one (`sources/extracted/covers-pdf/`, saved by `sources/add_pdf.py`); else covers found on their own (`sources/covers-found.csv`, images in `sources/extracted/covers-found/`, saved by `sources/add_cover.py`); otherwise the front from `sources/extracted/covers-2004-2016/` if we have it (marked `note: thumbnail | straightened | no-text | no-logo` for weak images; the tilted mock-up photos are straightened by a perspective transform, never redrawn), and no back cover; IDs are the EPUB file numbers (`yazi_00557` → 557), `source` is the EPUB folder
  - author and academic title from the header (a trailing title in the name is split off), section from the label (BAŞYAZI, KALBİN ZÜMRÜT TEPELERİ), category from the label (the CD category of that name, else a new topic under Konular; Başyazı gets no topic)
  - images resolve inside the EPUB; images standing between paragraphs become block images
  - corrections go under `epubs:` in `fixes.yaml`, with the same fields as for CDs
  - the issue page says the covers and page numbers are missing; the to-recover list gets one row per issue for each
- Every merged field records its source, so a wrong attribution can be traced.

### Pipeline (`pipeline/`)
- Command: `uv run sizinti-import --issue 252 [--review] [--dry-run]`, reading from `sources/extracted/`. Re-running gives byte-identical output; an issue's folders are regenerated from scratch.
- `--review` also writes `pipeline/review/<n>.html` (gitignored): the CD's original HTML next to the rendered Markdown, for every article.
- Reads the Access DB with `access-parser`, plus a small, tested decoder for Access "Numeric" columns (they come back as raw 17-byte values).
- Applies `fixes.yaml`:
  - issue 522 → 252 (and the author of that Ölçü, as the EPUB gives for all 257 others)
  - unknown author IDs → `bilinmiyor`
  - missing category IDs → the EPUB's label, or none
  - stray top-level topics moved under Konular
  - duplicate "Damlalar" dropped; stray record 571 "uıo" (a copy of issue 25's "Hisablaşma") dropped
  - titles trimmed
  - title typos, as decided in `notes/title-typos.md`
  - volumes 1–20 (`notes/title-typos-1979-1999.md`): title typos and one spelling per recurring column; the rules `lowercase_ve` and `colon_spacing` (`title_rules`) for every title; untitled articles named after their category; author names with a trailing title split ("Suat Yıldırım Doç. Dr."); duplicates dropped; `text: missing` where the sources hold another article's text, `text: epub` where only the EPUB has the right one; `section: null` for a book review titled like the Ölçü column
  - `printed:` what was read in a printed issue or its PDF, one block per issue: first pages, printed titles, authors, academic titles and bylines, whether an Ölçü was printed, and printed sections the EPUB lacks. The last two go to `issue.json` as `printed: {olcu, missing}`, for the to-recover list only
  - `added:` in a `printed` block: an article the EPUB lacks, with its text taken from the issue's PDF (`sources/printed-articles/`)
  - `text_from:` (EPUB-only issues) for an empty record whose text sits in another record
  - `check:` notes on anything uncertain; they go to the article's `to_check` and the to-recover list
  - 2004–2016 (`notes/title-typos-2004-2016.md`): title typos and series spellings under `epubs:`; the rule `series_number` (" - 2") for every title
  - one name per author (`author_variants`, `notes/author-names.md`), for every source; names match by slug
- Converts article HTML → Markdown (see "Article body format").
- After every import, writes `content/reports/to-recover.md`: everything the sources lack (missing images, image-only texts, unknown authors, missing titles, categories, page numbers, covers), by issue and page, for checking against the printed issues. Articles whose text is known to be missing carry `text_missing` in their front matter.
- Images: Pillow → WebP quality 80, max 1600 px wide. Covers are written as `cover-front.webp` and `cover-back.webp`, plus 400 px thumbnails (`-tn`); article images get no thumbnails (most are under 700 px).
- Writes a report of everything it changed or couldn't resolve: old → new titles and image names, missing images, unknown IDs.
- Libraries: `access-parser`, `beautifulsoup4` (custom HTML → Markdown converter), `Pillow`, `PyYAML`, `markdown-it-py` + `mdit-py-plugins` (review page); `zeyrek` (optional) for checking titles.

### Article front matter
Example (a real article from issue 252):
```yaml
id: 3842                 # original DB ID, kept for traceability
source: cd-21-25         # IDs are unique per CD only
title: Ben Hasan'ın Böbreğiyim
slug: ben-hasanin-bobregiyim
issue: 252
volume: 21
year: 2000
month: 1
page: 16                 # printed first page; an issue's contents are listed in page order
page_end: 19             # page before the next article starts; null for the last article (shown as "s. 16–19")
section: null            # başyazı / ölçü / şiirler / kalbin-zumrut-tepeleri (from the EPUB where the CD has none)
category: tip
author: y-selim-yilmaz   # or "bilinmiyor"
author_title: Prof.Dr.   # academic title as printed at the time
byline: null             # what the magazine printed, when it differs from author ("Sızıntı", "* * *")
images: [ben-hasanin-bobregiyim-1.webp, ben-hasanin-bobregiyim-2.webp]
glosses: {asgarî: asgar, biyokimyevî: biyokimyevi}  # word as written → gloss key (from the EPUB)
first_published_in: null # issue number, when this is a reprint
republished_in: []       # issue numbers where it was printed again
audio: null              # recording: {file: ses-1/415/<slug>.mp3, bytes, seconds} or {link, seconds}; part when it isn't the whole article
text_missing: null       # why the text is missing, when the sources hold another article's text (page says so)
to_check: []             # what to compare with the printed issue; listed in content/reports/to-recover.md
sources: {author: cd, category: cd, glosses: epub}   # where each merged field came from (cd / epub / fixes / print)
```
- Images are renamed `<article-slug>-<n>.webp`, because the source names (`tmp6D-16.jpg`) mean nothing. The pipeline report keeps the old → new mapping.
- Page ranges are derived: an article ends on the page before the next article in the printed contents. If the next article starts partway down the same page, the range is one page short; the data can't tell, but print can (`page_end` in a `printed` block). Shown as "s. 2–6", or "s. 42" for one page or an unknown end.
- Page numbers: 933 of 994 articles have one. The 61 without are the 60 "Ölçü veya Yoldaki Işıklar" columns and "Canım Annem".
- **Ölçü** is stored as an article with `section: olcu` and `page: null`. The issue page shows it as a block next to the covers, with aphorisms split on "* * *". It also gets its own article page, for search and links.
- **Printed issue as PDF**: `issue.json` has `pdf: {file, bytes, pages}` for issues in `sources/printed-pdfs.csv`; the site links the file on the GitHub release `pdf` (address in `site/src/lib/format.ts`).
- **Recordings**: `audio` comes from `sources/audio.csv` (issue + article ID), written by `sources/make_audio.py`: one per article, the magazine's own reading before others, mono 48 kbit/s 24 kHz MP3 (compared by ear with the originals: no audible difference), without the original's tags. 48 kbit/s is 21.6 MB an hour, about 5 MB an article and 65 MB a complete issue.
- **Author display**: when `byline` is set, the article shows the author plus "Dergide 'Sızıntı' imzasıyla yayımlandı" (or "imzasız" for "* * *").

### Article body format
The source holds no print layout (columns, fonts, pull quotes). It's flowing text with floated images, so the magazine look comes from the site's templates, not from the content.

Measured on volumes 21–25 (994 articles) and checked against all 4,866 articles of volumes 1–25, the source HTML uses only a small set of features. Each maps to Markdown like this:

| Source HTML | Used in | Markdown |
|---|---|---|
| `<p>`, `<br>` | all | paragraphs; `<br>` → hard line break (poems keep their lines) |
| `<b>`, `<i>` | 518 / 132 articles | `**bold**`, `*italic*` |
| `<img>` (2,198) | 904 articles | `![](file.webp){.class width=… height=…}` in its original position, with a class from its role: `.opening` (first image, alone at the top: the printed opening banner with title art and author), `.left` / `.right` / `.center` (from `align`), `.wide` (`width` ≥ 600), `.inline` (inside a line of text, e.g. an Arabic verse), none (a block image at natural size) |
| `<center>` | 99 articles | `::: center` block |
| `<sup>`, `<sub>` | 6 articles | kept as inline HTML |
| `<table>` | 2 articles | kept as inline HTML |
| `<a href>` | 9 articles | Markdown links |
| Garbled tags `<±Ğ>`, `<±Ñ ±Ò="…">`, `<±Ó>`, `<±Î>` (cd-21-25, 14 articles; the EPUBs have them too) | footnote numbers, glossed words in Azerbaijani poems, one table | restored as `<sup>`, `<abbr title="gloss">`, `<table>`, `<br>` |
| Symbol font (`<font face="Symbol">p</font>`) | 8 CD issues | translated to the character it shows (π, α, √…) |
| Text in angle brackets (`<yaratılmışlar>`) | ~10 articles | escaped and kept as text; listed in the report |
| `<style>`, `<script>`, Word's `o:`/`st1:`/`v:`/`w:` tags | Word HTML | `<style>`/`<script>` dropped; Word tags unwrapped |
| `<font>`, `<span>`, `style`, Word `mso-*` | ~250 articles | dropped; the site's CSS does the styling |
| "* * *" on its own line | most columns | Markdown thematic break, shown as "* * *" |

- Rendering: `markdown-it` + `markdown-it-attrs` (image classes) + `markdown-it-container` (`::: center`). Every unescaped `*` in the content is an italic or bold mark (the pipeline escapes the text's own asterisks), so the renderer pairs marks that CommonMark leaves in the text, such as `*“Pencik”*in` and `*one**two*` (`emphasis()` in `site/src/lib/server/markdown.ts`).
- Images are content, not decoration: small images are often Arabic or Persian verses, hadith or prayers set as pictures, and the last image is often the author's e-mail badge. All are kept.
- Image captions: we don't yet know how they're marked in the source (about 225 articles have an image followed by italic or centered text). Issue 252 has none; the rollout will show.
- Pilot check (done for 252): all 16 articles' plain text is identical to the original; side-by-side review page for visual checks.

### Site (`site/`)
- Loads content at build time (`import.meta.glob` in `src/lib/server/`, server-only) and renders Markdown with markdown-it. No content is fetched at runtime.
- Images: `site/static/img` is a symlink to `../../content/images`, so they're served at `/img/<issue>/<file>` and copied into `build/` by the static adapter.
- Reading pages ship no framework JavaScript (`csr = false`). Only `/ara/` (search) turns it on. Pages with a recording load one small plain script, `static/listen.js`, for the player; without JavaScript the browser's own player is shown.
- Search engines: `noindex, nofollow` on every page until the rights holder agrees (see `docs/deploy.md`).
- Every link is a full page load (`data-sveltekit-reload` on `<body>`), so the build deletes the `__data.json` files SvelteKit writes for client-side navigation (`scripts/drop-page-data.mjs`; ~75 MB at 300 issues).
- **Search** (Pagefind, built after `vite build`):
  - Only article pages are indexed (`data-pagefind-body`), with meta (title, issue, author, pages), filters (yıl, kategori, bölüm, yazar) and a sort by issue.
  - **Turkish without Turkish letters**: Pagefind ignores the marks on ç ğ ö ş ü â î û, but treats ı as its own letter and lowercases I to i. So each article carries a hidden ASCII copy of its text after a "⸻" marker (weight 0.1). The search page searches the query as typed and in ASCII. It always builds the excerpt from the original text, mapping a match in the copy back to the same word occurrence in the original.
- URL scheme (permanent once launched):
  - `/` home: volumes as cover grid
  - `/cilt/21` a volume's issues
  - `/sayi/252` an issue: covers and table of contents in printed page order
  - `/sayi/252/<article-slug>` an article (issue number in the URL, because recurring columns repeat titles)
  - `/yazar/` all authors; `/yazar/<slug>`, `/yazar/bilinmiyor` all articles by an author / with unknown author
  - `/konu/` all categories; `/konu/<slug>` all articles in a category
  - `/404.html` for unknown paths (static hosts serve it)
  - Every page URL ends in `/` (pages are `/path/index.html`); links are root-absolute (`paths.relative: false`) and built with `#lib/href.js`
  - `/ara` search
- Slugs: Turkish letters transliterated (ç→c, ğ→g, ı→i, ö→o, ş→s, ü→u), lowercase, hyphenated; `-2` suffix on a clash.
- Interface language: Turkish (`<html lang="tr">`).
- JavaScript only where needed (search, menus). Pages read fine with JavaScript off.

## Data Storage
- **Primary Storage**: files in git (`content/`). No database.
- **Data Access Layer**: pipeline writes files; site reads them at build time (Vite glob imports).
- **Caching Strategy**: CDN caching by the host. Image filenames are stable, so they cache well.

## Communication/Integration Patterns
- **Internal**: the pipeline writes `content/`; the site reads it. No other coupling.
- **External**: recordings from the organization's `ses-1`, `ses-2`… (same address), PDFs from the GitHub release `pdf`, links to SoundCloud. Nothing else.

## Authentication & Security
- **Auth Method**: none for readers. GitHub organization membership for maintainers.
- **Access Control**: GitHub roles. No secrets in the repository. Deployment uses the built-in Actions token.

## Build & Package
- **Build Tools**: Vite (SvelteKit); Pagefind (search index, run on the build output)
- **Package Manager**: uv (pipeline), npm (site)
- **Distribution Format**: a static folder (`site/build/`) that runs on any static host

## Testing Strategy
- **Unit Testing**: pytest for the pipeline (Numeric decoder, HTML → Markdown, slugs, applying fixes).
- **Integration Testing**: `npm run check:links` checks that every internal link and image in the built site resolves (`site/scripts/check-links.mjs`).
- **Other Testing**: side-by-side review of the pilot issue against the source; screenshots at phone and desktop widths, light and dark (`tools/shots.py`, headless Chromium); `svelte-check`.

## Deployment/Distribution
- **Deployment Target**: GitHub Pages.
  - GitHub organization `sizinti-arsivi` (name free on 2026-12-25), repository `sizinti-arsivi.github.io`.
  - Site at **https://sizinti-arsivi.github.io/**, served from the root path. When the rights holder adds their own domain later, GitHub redirects the github.io address to it and every path stays the same, so links shared before then keep working.
- **Infrastructure**: GitHub Actions builds the site on push to `main` and deploys with `actions/deploy-pages`. The pipeline runs locally, because source CDs are not in the repository.
- **Limits that matter**: published site ≤ 1 GB; about 100 GB/month bandwidth (soft limit).
  - Measured: CD 21–25 images go from 222 MB (JPEG) to ~83 MB (WebP), ~95 MB with thumbnails.
  - The full 1979–2016 run is roughly estimated at 0.6–0.8 GB. That fits, but is close to the limit.
  - If it outgrows the limit, images move to a second repository/site. Image URLs go through one configurable base URL, so article pages and their URLs don't change.
- **Recordings are separate**: each repository `ses-N` is its own Pages site with its own 1 GB and 100 GB/month, published from its `main` branch at `/ses-N/`. `ses-1` starts with 161 files, 861 MB. `make_audio.py` fills a folder to 950 MB, then starts the next; files never move, so addresses are permanent.
  - Why not release assets: GitHub serves them as downloads (`application/octet-stream`, `nosniff`), which players in Safari may refuse.
  - Rejected: Amazon S3 and Azure storage. Both need an account in a person's name with a payment card, free use is limited in time or amount, and heavy traffic is billed. That works against both privacy and handover.
- **Public by default**: a GitHub Pages site is public even when its repository is private. Sharing the github.io address is a deliberate choice to show the work.
- **Domain**: the free github.io address for now. Çağlayan dergisi buys their own domain when they take over.
  - Avoid `.tr`, which is under Turkish jurisdiction.
  - Free on 2026-12-25: `sizintiarsivi.com`, `sizintiarsivi.org`, `sizintiarsiv.org`, `sizintidergisi.org`.
- **Rejected: Azure Static Web Apps (free plan)**. Its 250 MB app size cap would fill at about a third of the run, and it needs an Azure subscription tied to a person, which makes handover harder.

## Development Tools
- **Version Control**: Git; GitHub organization `sizinti-arsivi` (created by the project owner, handed over later)
- **Code Quality**: ruff (Python); TypeScript strict, ESLint, Prettier, `svelte-check` (site)
- **CI/CD**: GitHub Actions: build site → Pagefind → link check → deploy

## External Dependencies
- GitHub (repository, Actions, Pages)
- SoundCloud (links to 15 readings; nothing embedded)
- Python: `access-parser`, `beautifulsoup4`, `markdownify`, `Pillow`, `PyYAML`, `zeyrek`, `pytest`, `ruff`
- npm: `@sveltejs/adapter-static`, `markdown-it`, `markdown-it-attrs`, `markdown-it-container`, `yaml`, `pagefind`, `tailwindcss`, `@fontsource-variable/fraunces`, `@fontsource-variable/source-serif-4`
- Dev only: Playwright (via `uv run --with playwright`) for screenshots with `tools/shots.py`
