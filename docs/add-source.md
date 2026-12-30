# Add a source or an issue

How to bring more of the magazine into the archive: another issue from a CD we already have, a new CD, or (later) issues that exist only in the EPUBs.

## Import another issue from a CD we have

1. Make sure the sources are extracted (docs/build.md, step 1).
2. Dry run, to see which CD and EPUB the pipeline will use:

   ```
   cd pipeline
   uv run sizinti-import --issue 253 --dry-run
   ```

3. Import with a review page:

   ```
   uv run sizinti-import --issue 253 --review
   ```

4. Read `content/reports/253.md`:
   - **Fixes applied**: check they are right for this issue.
   - **Warnings**: missing images, unknown tags, authors the CD and EPUB disagree on.
   - **EPUB articles without a CD match**: titles that didn't line up.
5. Open `pipeline/review/253.html` in a browser and compare the original with the converted text, especially poems, images inside sentences, and articles that are only an image.
6. Build the site and look at the issue (docs/build.md, steps 3–4).
7. Commit `content/` (and `pipeline/fixes.yaml` if you changed it).

## Correcting data

**Article text is never edited**, except to put back letters destroyed by a broken encoding (`damaged_letters`). Only metadata is corrected, and only in `pipeline/fixes.yaml`, each entry with a reason:

```yaml
cds:
  cd-21-25:
    articles:
      5368: {issue: 252, reason: "Issue typo in source (522); issue 252 has no other Ölçü"}
      3843: {title: "Evdeki Sinsi Düşmanlar", reason: "Title typo"}
      571: {drop: true, reason: "Stray copy of an article from issue 25"}
```

- Per-article fields: `issue`, `title`, `drop`, `author` + `byline`.
- Spellings that should be the same everywhere go under `title_variants`.
- One author under several names goes under `author_variants`: the name to show, the other names, a reason. It applies to every source.
- Article IDs are unique **per CD only**, so fixes are listed under the CD's folder name.
- Decisions are the project owner's (after handover, the rights holder's). Show the evidence and a suggestion first. Record the decision in `notes/` (private repository `workspace`, folder `sizinti/`) as well as in `fixes.yaml`.

After changing `fixes.yaml`, re-import the issues it affects.

## The PDF of a printed issue

Issues listed in `sources/printed-pdfs.csv` get a "PDF olarak indir" button on their page. The files are assets of the release `pdf` in this repository, not part of the site (GitHub Pages allows 1 GB) or of git. Deleting an asset takes the PDF offline.

1. Check, copy and list it: `uv run --no-project --with pymupdf --with ./pipeline python sources/add_pdf.py 400 <file.pdf> <where it was found>`. It also saves the first and last pages as the covers (`materials/extracted/covers-pdf/400-front.png`, `400-back.png`); they replace a recovered front cover. For a PDF of page images (no text), look at the covers yourself and add `--scan`. If it finds no matching DPP number on the last page, look at the back image and delete it if it isn't the cover.
2. Re-import the issue: `cd pipeline && uv run sizinti-import --issue 400`
3. **Before** deploying, upload it: `gh release upload pdf ../../materials/archives/print-2004-2016/sizinti-400-mayis-2012.pdf`

To take one offline: `gh release delete-asset pdf <file>`, remove its line from the list, re-import the issue. The covers stay until you delete their images in `covers-pdf/` too.

## An article the sources lack

When a printed issue has an article that is in neither the CDs nor the EPUBs, its text can come from the PDF:

1. Put the text in `sources/printed-articles/<issue>-<page>.html` (paragraphs, italics and bold as printed; words divided at line ends joined again) and its pictures beside it. Compare every line with print.
2. List it under `added` in the issue's `printed` block in `pipeline/fixes.yaml`: `id` (issue and page: 430477), `page`, `title`, `author`, `author_title`, `category`, `text`.
3. Re-import the issue. `sources: {text: print}` in the front matter shows where it came from.

## Recordings

Articles listed in `sources/audio.csv` can be listened to on their page. The files are not in this repository: they are in the public repository `sizinti-arsivi/ses-1` (then `ses-2`…), which GitHub Pages serves at `/ses-1/`. Clone it next to this repository.

1. Put the original in `materials/archives/audio/` and add a line to `sources/audio-matches.csv` (which recording belongs to which article; `also_in`: other issues that printed the same text; `part`: what is read, when it isn't the whole article). A track with source `SoundCloud` is linked, not copied.
2. Make the files and the list: `uv run --no-project --with imageio-ffmpeg python sources/make_audio.py`. It converts only what is new, and starts `ses-2` when `ses-1` is nearly full (1 GB is the limit).
3. Re-import the issues: `cd pipeline && uv run sizinti-import --issue 415`
4. **Before** deploying the site, commit and push the new files in `ses-1` and wait until one opens at `https://sizinti-arsivi.github.io/ses-1/<issue>/<slug>.mp3`. A new repository is set up as in docs/deploy.md.

To take one offline: delete the file in `ses-1`, remove its line from `sources/audio-matches.csv`, run `make_audio.py` again and re-import the issue.

When a corrected title changes an article's address (slug), update it in `sources/audio-matches.csv` too, and rename the file in `ses-1`.

## A cover found on its own

For issues from 2004 on without a PDF: `uv run --no-project --with pymupdf --with ./pipeline python sources/add_cover.py 421 front <file> - <where it was found>`, then re-import the issue. In place of `-`, a weak image gets a note that appears under the cover: `thumbnail`, `no-text` or `no-logo`. Artwork without the magazine's logo is used for back covers only.

## A new CD

1. Add the archive to the sources folder and run `python3 sources/extract.py <folder>`.
2. Add it to `sources/README.md` with its size and SHA-256, and to the private `sources` repository's release.
3. Check the new database for problems before importing. Look at what `notes/sources.md` lists for the other CDs:
   - missing author or category IDs
   - wrong issue numbers
   - duplicate articles
   - typos in titles
   - images referenced but missing
4. Add the findings to `notes/sources.md`, decide the fixes, and import issue by issue as above.

## EPUB-only issues (2004–2016)

Not supported by the pipeline yet: `sizinti-import` stops when no CD covers the issue. These issues have no page numbers and few images or covers in the EPUBs, so they need their own import path (specs/TECH-SPEC.md, "Sources and merging"). The Yumpu scans (`notes/sources.md`) may provide covers and page numbers.
