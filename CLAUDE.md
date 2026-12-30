# Sızıntı Archive

Reviving **Sızıntı dergisi** (monthly magazine on science, culture and faith, 1979–2016, 449 issues; closed in 2016) as a statically generated website: every issue, article, image, author and category, with search, and recordings of the articles that were read aloud.

Rights belong to **Çağlayan dergisi**; the project owner is talking to them. Everything must be easy to hand over to them (see "Transferable" in `specs/BRD.md`).

## Workspace

```
specs/      BRD.md (scope), HLD.md, TECH-SPEC.md: read these before changing direction
notes/      findings: sources.md (all source data and its problems), title-typos.md (decided)
tasks/      blitz-specs stories and tasks; finished ones move to tasks/done/
sources/    original CDs and EPUBs: archives/ and extracted/ are gitignored; README.md, manifest.json, extract.py
pipeline/   Python CLI: sources → content/ (fixes.yaml = all metadata corrections)
content/    the archive as files: Markdown articles + JSON indexes + WebP images (pipeline output, committed)
site/       SvelteKit app that builds static pages from ../content
docs/       how-tos: build.md, deploy.md, add-source.md, handover.md
.github/    workflows: deploy.yml (build, check, publish to GitHub Pages), pipeline-tests.yml
```

## Privacy (important)

- **Never put the project owner's real name, e-mail address or local username anywhere public**: not in files, commit messages, commit authors, the site, or published artifacts. Their safety depends on it. Refer to them as "the project owner".
- Commits in this repository are authored as `sizinti-arsivi` with the admin account's GitHub noreply address (repo-local git config). Don't change it.
- Don't write local paths that contain a username (e.g. `C:\Users\<name>`) into the repository; use placeholders.

## How we work

- **Blitz-specs flow**: BRD → HLD → TECH-SPEC → stories → tasks (the `blitz-specs` skill). Work task by task; tick "Done When" items; when a story is complete, move it and its task files to `tasks/done/`.
- **Pilot first**: everything is built for **issue 252 (Ocak 2000)** end to end, reviewed with the project owner, and only then rolled out (1979–2003 from the CDs, then 2004–2016 from the EPUBs). Don't generalize to all issues before the pilot is accepted.
- **The project owner decides data corrections**: show the evidence and a suggestion, then let them decide. Record decisions in `notes/` and `pipeline/fixes.yaml`, each with a reason.
- **Keep the specs current**: when a decision changes, update the BRD or TECH-SPEC, and add new findings about the data to `notes/sources.md`.
- Specs, notes and code are in English; the site interface is Turkish.

## Key decisions (details in specs/)

- **Article text is never edited.** Corrections are metadata only (titles, issue numbers, authors, categories), applied from `pipeline/fixes.yaml` and listed in the pipeline report. One exception: characters that a broken encoding destroyed in the source files are put back (`damaged_letters` in `fixes.yaml`, see "Damaged characters" in `notes/sources.md`), after the project owner approves.
- **Stack**: Python 3.12 + uv for the pipeline; SvelteKit 3 + Svelte 5 (`adapter-static`, everything prerendered, config lives in `site/vite.config.ts`) + Tailwind 4 (reset + utilities; hand-written CSS with tokens in `site/src/app.css`, no daisyUI) for the site; Pagefind for search; markdown-it with attrs and container plugins. `content/` is the only contract between pipeline and site.
- **Hosting**: GitHub Pages, organization `sizinti-arsivi`, repository `sizinti-arsivi.github.io` (public; site at https://sizinti-arsivi.github.io/), served at the root path so URLs survive a later custom domain. Archives go to the private repository `sizinti-arsivi/sources` as release assets. Pushes go over HTTPS with the GitHub CLI signed in as the organization's admin account (credential helper set for this repository only).
- **Audio**: the rights holder agreed to publishing the recordings (told by the project owner, 2026-12-30). One recording per article, mono 48 kbit/s MP3, made by `sources/make_audio.py` and listed in `sources/audio.csv`. **No audio file goes into this repository**: they live in public repositories `sizinti-arsivi/ses-1`, `ses-2`… (GitHub Pages, up to 1 GB each), served at `/ses-1/…` on the same address. SoundCloud tracks are only linked. Reader names are not shown.
- **Not indexed yet**: every page has `noindex, nofollow` (`site/src/app.html`) until the rights holder agrees; `robots.txt` allows crawling so the tag is seen.
- **URLs** (permanent once launched): `/cilt/21`, `/sayi/252`, `/sayi/252/<slug>`, `/yazar/<slug>` (`/yazar/bilinmiyor` for unknown), `/konu/<slug>`, `/ara`.
- **Contents in printed page order** with page ranges ("s. 2–6": `page` from `SAYFA`, `page_end` = next article's page − 1).
- **Ölçü** ("Ölçü veya Yoldaki Işıklar", aphorisms, no page number) is shown as its own block next to the covers on the issue page.
- **Authors**: where the EPUB names an author but the magazine printed "Sızıntı" or "* * *", show the author plus the note "Dergide 'Sızıntı' imzasıyla yayımlandı" (`byline` field).
- **One author, one name**: names that are the same person are merged by `author_variants` in `fixes.yaml` (decided in `notes/author-names.md`; its section C lists look-alikes to keep apart). The merged page has one address, so decide merges before launch.
- **Design**: Direction A, "print character" (chosen 2026-12-26): Fraunces + Source Serif 4, paper tone, masthead red, red page boxes, printed opening banner first. The masthead is the magazine's logo, traced to SVG (`tools/logo/`, regenerate with its script). Tokens and rules: `notes/design.md`; pages: `site/src/routes/sayi/`. Cover popups use `<dialog>` + invoker commands, no framework JS.

## Sources: what to know

- **CDs** (`sources/extracted/cd-01-05` … `cd-21-25`): one Access DB (`sizinti.mdb`) + `resimler/` per CD. Primary source for 1979–2003: text, page numbers, full images, covers (`<vol>/<n>/1.jpg` front, `2.jpg` back), and 107 scans of printed contents pages (`içindekiler.jpg`).
- **EPUBs** (`sources/extracted/epub-*`): generated from a website, very likely sizintiarsiv.com. Only source of articles for 2004–2016. For 1979–2003 the text is identical to the CDs; they add real author names, clean section labels and Ottoman word glosses (no definitions). No page numbers, and covers only up to 2003.
- **Covers 2004–2016** (`sources/extracted/covers-2004-2016/`, list in `sources/covers-2004-2016.csv`): front covers for 140 of the 149 issues, recovered via the Wayback Machine; 66 are weak (33 thumbnails, 33 tilted photos the pipeline straightens). Issues with a PDF take both covers from it (`sources/extracted/covers-pdf/`); single covers found elsewhere are listed in `sources/covers-found.csv`. Artwork without the magazine's logo is used for back covers only, with a note under it. AI-redrawn covers are not used.
- **Re-extracting**: `python3 sources/extract.py`. RARs need Windows `tar.exe` via WSL, because Linux libarchive 3.7 fails with CRC errors.
- **Never commit or publish the source archives** (too big for git, and not ours to publish). Planned home: release assets in a private `sizinti-arsivi/sources` repository. The one exception, decided by the project owner: PDFs of printed issues listed in `sources/printed-pdfs.csv` are offered for download, as assets of the public release `pdf` (`docs/add-source.md`).

## Data gotchas

- Volumes run **February → January** (cilt 1 = Feb 1979; issue 252 = Jan 2000). The EPUBs are split by calendar year instead.
- `access-parser` returns Access Numeric columns as 17-byte values: the integer is `int.from_bytes(b[13:17], 'little')`. Some values come as strings with a trailing dot (`'252.'`).
- Article IDs are unique per CD only. The same author IDs are missing from every CD (ID 4, IDs 158–184).
- `USTMENU` (section) is empty for all of volume 21. Top-level categories mix real sections with stray topics.
- Image paths in article HTML mix `\` and `/` and letter case (`Resimler/` vs `resimler\`): match case-insensitively.
- Seven poems exist only as images (e.g. "Sır Burcu"); the EPUB lost those images.
- Known data problems and their fixes: `notes/sources.md`, `notes/title-typos.md`.
- Anything the sources lack (images, authors, texts, titles…) goes on `content/reports/to-recover.md`, regenerated by every import, to be checked against the printed issues later. Don't guess missing data.

## Site gotchas (SvelteKit 3)

- Use the `#lib` alias with an explicit `.js` extension: `import { x } from '#lib/format.js'` (`$lib` is gone).
- Links: `href('/route/[param]', { param })` from `#lib/href.js` (wraps `resolve()` from `$app/paths` and adds the trailing slash; `base` is gone). Links are root-absolute (`paths.relative: false`). Content images are served from `/img/<issue>/` via the symlink `site/static/img → ../../content/images`.
- Content is read at build time in `site/src/lib/server/` (server-only); pages get plain data from `#lib/server/pages.js`.
- `{@html}` is only used for Markdown rendered at build time from our own `content/`, and for search excerpts built from our own pages.
- No client-side navigation: `<body data-sveltekit-reload>` and the build deletes every `__data.json`. Don't add `goto()` or preloading without undoing both.
- Search: Pagefind runs in `npm run build` (so `/ara/` only works on a build, not in `npm run dev`). Article pages carry a hidden ASCII copy of their text after a "⸻" marker so searches typed without Turkish letters work; `/ara/` maps matches back to the original for excerpts. Keep the marker and the copy in sync if the article page changes.
- The article player is server-rendered markup (`Listen.svelte`) plus a plain script, `site/static/listen.js`, loaded only on pages with a recording. `npm run dev` and `http.server` don't have the recordings (they come from `ses-1`).
- Don't name classes after Tailwind utilities (`contents`, `hidden`, `table`, `block`, `flex`, `container`…), or after daisyUI components (`status`, `label`, `card`…) if daisyUI ever comes back. Tailwind finds the word in the source and adds a global rule: a `class="contents"` section got `display: contents` and broke the issue page grid.

## Commands

Fill in as they're implemented:
- Pipeline: `cd pipeline && uv run sizinti-import --issue 252 [--review]` (also ranges and lists: `6,13,301-303`; review page → `pipeline/review/252.html`)
- Pipeline tests / lint: `cd pipeline && uv run pytest && uv run ruff check && uv run ruff format`
- Site: `cd site && npm run dev` / `npm run build` / `npm run check` / `npm run check:links` (after a build); preview the build with `python3 -m http.server 4173 --directory site/build` (not `vite preview`: it indexes files at start, so after a rebuild it serves stale pages and 404s new CSS until restarted)
- Screenshots for visual checks (serve the build first): `uv run --with playwright python tools/shots.py <out_dir> issue=/sayi/252/@phone popup=/sayi/252/:click=button.trigger samt=/sayi/252/samt/:full:dark`
