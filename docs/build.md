# Build

How to turn the sources into content, build the website, and check it. Written for someone new to the project.

## What you need

- Linux, or Windows with WSL (Ubuntu). Extracting the CD archives needs WSL: see step 1.
- Python 3.12 and [uv](https://docs.astral.sh/uv/) for the pipeline.
- Node.js 22 and npm for the site.
- About 5 GB of disk for the source archives and what is extracted from them.

```
mkdir -p sizinti/repos && cd sizinti/repos
git clone <repository url>
cd sizinti-arsivi.github.io
```

The source files go two folders above the repository, in `sizinti/materials/`. To keep them somewhere else, set `SIZINTI_MATERIALS` to that folder. Commands below start in the repository.

## 1. Get the sources (only to import issues)

The CD archives and EPUBs are not in git (too big, and not ours to publish). They are listed with checksums in `sources/README.md`, and kept as release assets in the private `sources` repository of the GitHub organization.

1. Download the 13 archives into one folder, e.g. `~/sizinti-sources/`.
2. Copy and extract them:

   ```
   python3 sources/extract.py ~/sizinti-sources
   ```

   This fills `materials/archives/` and `materials/extracted/` and rewrites `sources/manifest.json`. Check that the SHA-256 values in the manifest match `sources/README.md`.

The CD archives are RAR files. Linux's own extractor fails on them, so the script uses Windows' built-in `tar.exe`. That is why it needs WSL.

You can skip this step if you only want to build the site: `content/` is already in git.

## 2. Import an issue (pipeline)

```
cd pipeline
uv run sizinti-import --issue 252 --review
```

This writes:
- `content/issues/252/`: `issue.json` and one Markdown file per article
- `content/images/252/`: WebP images
- `content/reports/252.md`: every fix, merge and image rename, plus anything that needs attention
- `pipeline/review/252.html`: the original CD text next to the converted text, for checking by eye

Re-running gives identical output. Corrections to titles, issue numbers or authors go in `pipeline/fixes.yaml`, never in the content files: see `docs/add-source.md`.

Tests and lint:

```
uv run pytest
uv run ruff check && uv run ruff format --check
```

## 3. Build the site

```
cd site
npm ci
npm run check        # type check
npm run build        # pages in build/, then the search index (Pagefind)
npm run check:links  # every internal link and image resolves
```

`npm run dev` starts a live-reloading development server. Search (`/ara/`) only works on a build, because the search index is made by `npm run build`.

## 4. Look at it

Serve the build and open http://localhost:4173/:

```
python3 -m http.server 4173 --directory site/build
```

Use this instead of `vite preview`: that one indexes the files when it starts, so after a rebuild it serves stale pages until restarted.

Screenshots at phone and desktop width, for checking layout without a browser at hand:

```
uv run --with playwright python tools/shots.py /tmp/shots home=/ issue=/sayi/252/@phone samt=/sayi/252/samt/:full:dark
```

## Where things are

| Path | What |
|---|---|
| `pipeline/fixes.yaml` | every metadata correction, each with a reason |
| `content/` | the archive: what the site is built from |
| `site/src/routes/` | the pages: `sayi/` (issues, articles), `cilt/`, `yazar/`, `konu/`, `ara/` (search) |
| `site/src/lib/server/` | reads `content/` at build time |
| `site/src/app.css` | design tokens (colors, fonts) |
| `specs/`, `notes/` | scope, design, decisions and findings: in the private repository `workspace`, folder `sizinti/` |
