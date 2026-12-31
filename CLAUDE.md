# Sızıntı Archive: site, pipeline, content

The website of **Sızıntı dergisi** (1979–2016, 449 issues): `pipeline/` turns the source files into `content/`, `site/` builds static pages from it. Folders: `README.md`. How-tos: `docs/`.

Specs, notes and decisions are in the private repository `sizinti-arsivi/workspace`, folder `sizinti/`, which normally sits two folders above this one: read its `CLAUDE.md` first.

## Rules

- **This repository is public, and a push to `main` publishes the site.** Ask the project owner before pushing.
- **Never put the project owner's real name, e-mail address or local username in it**: not in files, commit messages or commit authors. No local paths with a username. Commits are authored as `sizinti-arsivi` (repo-local git config); don't change it.
- **Article text is never edited.** Corrections are metadata only, in `pipeline/fixes.yaml`, each with a reason, decided by the project owner.
- `content/` is written by the pipeline: change `fixes.yaml` or the pipeline and re-import, never the files.
- No source archives, PDFs or recordings in git (`sources/README.md`).
- Code and docs in English, the site's interface in Turkish.

## Site gotchas (SvelteKit 3)

- Use the `#lib` alias with an explicit `.js` extension: `import { x } from '#lib/format.js'` (`$lib` is gone).
- Links: `href('/route/[param]', { param })` from `#lib/href.js` (wraps `resolve()` from `$app/paths` and adds the trailing slash; `base` is gone). Links are root-absolute (`paths.relative: false`). Content images are served from `/img/<issue>/` via the symlink `site/static/img → ../../content/images`.
- Content is read at build time in `site/src/lib/server/` (server-only); pages get plain data from `#lib/server/pages.js`.
- `{@html}` is only used for Markdown rendered at build time from our own `content/`, and for search excerpts built from our own pages.
- No client-side navigation: `<body data-sveltekit-reload>` and the build deletes every `__data.json`. Don't add `goto()` or preloading without undoing both.
- Every page has `<Seo>` (title, description, canonical, previews): a new page needs one, and a line in `routes/sitemap.xml/+server.ts`.
- Search: Pagefind runs in `npm run build` (so `/ara/` only works on a build, not in `npm run dev`). Article pages carry a hidden ASCII copy of their text after a "⸻" marker so searches typed without Turkish letters work; `/ara/` maps matches back to the original for excerpts. Keep the marker and the copy in sync if the article page changes.
- The article player is server-rendered markup (`Listen.svelte`) plus a plain script, `site/static/listen.js`, loaded only on pages with a recording. `npm run dev` and `http.server` don't have the recordings (they come from the repository `ses-1`).
- Don't name classes after Tailwind utilities (`contents`, `hidden`, `table`, `block`, `flex`, `container`…), or after daisyUI components (`status`, `label`, `card`…) if daisyUI ever comes back. Tailwind finds the word in the source and adds a global rule: a `class="contents"` section got `display: contents` and broke the issue page grid.

## Commands

- Pipeline: `cd pipeline && uv run sizinti-import --issue 252 [--review]` (also ranges and lists: `6,13,301-303`; review page → `pipeline/review/252.html`)
- Pipeline tests / lint: `cd pipeline && uv run pytest && uv run ruff check && uv run ruff format`
- Site: `cd site && npm run dev` / `npm run build` / `npm run check` / `npm run check:links` (after a build); preview the build with `python3 -m http.server 4173 --directory site/build` (not `vite preview`: it indexes files at start, so after a rebuild it serves stale pages and 404s new CSS until restarted)
- Screenshots for visual checks (serve the build first): `uv run --with playwright python tools/shots.py <out_dir> issue=/sayi/252/@phone popup=/sayi/252/:click=button.trigger samt=/sayi/252/samt/:full:dark`
- Don't run an import and a site build at the same time: the import rewrites the files the build is reading.
- The source files are looked for in `../../materials` (`SIZINTI_MATERIALS` to change it). Without them the tests that need them are skipped, and nothing can be imported.
