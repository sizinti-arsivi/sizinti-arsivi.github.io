# Design

Input for the two design directions (story 02-DESIGN), and later the chosen direction and its tokens.
Guiding principle (BRD): **magazine character, modern reading**.

## What the magazine looked like

Sources: CD covers and contents scans (`sources/extracted/cd-*/resimler/`), Yumpu scans of issues 325 (Feb 2006) and 388 (May 2011), fgulen.com wallpapers. Details in `notes/sources.md`.

- **Masthead**: the word "Sızıntı" in a blackletter face, white on a red box (sampled `#F7040A`), with a cyan-blue drip running off the last letter (`#228DC7`). Under it: "Aylık İlim-Kültür Dergisi". Year, issue and ISSN sit in a small line next to it ("Ocak 2000 Yıl:21 Sayı:252").
  - The logo is the publisher's mark. Until 2026-12-26 the site used a typeset wordmark instead; **the project owner then chose to use the masthead itself** (a redrawn version, `tools/logo/source.png`), traced to `site/src/lib/assets/logo.svg` by `tools/logo/trace.py`. The favicon is its "S". If Çağlayan objects, the typeset wordmark is in git history (`site/src/routes/+layout.svelte` before the logo).
- **Covers**: a full-bleed photograph or illustration, with 3–5 cover lines (✔ bullets or ribbons) and a short text set large on the image: an aphorism from an old Başyazı, a verse quatrain, or the magazine's motto verse ("Sıza sıza göl olur…"). Back covers: another photo with a verse or prose passage.
- **Contents page ("İçindekiler")**:
  - 2002: large pastel heading, title in italic serif with dotted leaders to the page number, author on the next line, small images at the edge, the masthead and publisher block in a left column.
  - 2006: page numbers in solid red boxes, title in a bold condensed sans, author in italic under it, a ruled list.
  - 1986: two columns, title bold, author italic with dotted leaders to the page number.
- **Article openings**: a designed banner with title artwork and the author's name (and academic title), often an illustration. These are on the CD as the first image of each article (`.opening`).
- **Body**: two justified columns of serif text with first-line indents and no space between paragraphs. Small images of Arabic and Persian text sit in the lines. The author's e-mail badge ("irfan@sizinti.com.tr") closes many articles.
- **Fillers**: full-page or half-page photos carrying a verse quatrain (e.g. "Dünya ve Adam", Feb 2006 p. 8).
- **Ölçü**: four to six aphorisms separated by "* * *". Where it was printed is unknown.
- **Section marks**: "Kalbin Zümrüt Tepelerinde" has its own calligraphic banner. Başyazı openings are big and typographic.

## Constraints for the designs

From the magazine:
- Covers are the main way into an issue and a volume.
- The contents page follows print: page order, page ranges prominent, author under the title.
- The printed opening banner is kept with each article, because it carries the magazine's look and the author credit.
- Ölçü is a quotation block next to the covers, not an article in the list.
- A typographic identity: a serif with character for display, the masthead red as the accent.

From a modern reader:
- One reading column of at most about 70 characters, with generous spacing. Body text at least 18 px.
- Mobile first: everything works at 360 px. Covers and contents stack.
- No imitation of paper: no textures, page curls or flip animations.
- No JavaScript needed to read. Images have width and height, so nothing jumps while loading.
- Contrast WCAG AA in light and dark mode. The masthead red is too bright for text; use a deeper red for text and links.
- Turkish typography: `lang="tr"`, hyphenation on when text is justified, fonts with full Turkish coverage (ğ ş ı İ â î û).
- Fonts self-hosted (no CDN), free licenses, so the site stays transferable.

## Directions

Both are built as real SvelteKit pages with issue 252 content, at `/tasarim/a/…` and `/tasarim/b/…`.

- **A: print character.** Warm paper tone, Fraunces (display) and Source Serif 4 (text), red page-number boxes like the 2006 contents, large covers, the opening banner leading each article, justified text with first-line indents.
- **B: modern reading.** Neutral background, IBM Plex Sans (interface and headings) and Literata (text), small covers, an airy contents list with page ranges on the right, the opening banner as a secondary figure, left-aligned text with paragraph spacing.

## Decision (2026-12-26)

**Direction A, print character**, chosen by the project owner. Changes from their review:
- The contents must be visible without scrolling. On desktop the issue page puts covers and Ölçü in a left column and the contents beside them. On phones the order is covers (two side by side, smaller), contents, Ölçü.
- Clicking a cover opens it in a popup on the same page: a clear × button, Esc and a click outside all close it, and the browser's back button is never needed. Built with `<dialog>` + HTML invoker commands (`commandfor`/`command`), no framework JavaScript; a small fallback script in `site/src/app.html` covers older browsers. Component: `site/src/lib/components/CoverDialog.svelte`.

- Issues with a PDF show a red button under the covers, "PDF olarak indir", with the page count and size.

Implementation: `site/src/routes/+layout.svelte` (frame), `site/src/routes/sayi/[no]/` (issue), `site/src/routes/sayi/[no]/[slug]/` (article). The `/tasarim` mocks were deleted once these existed.

### Reading rules (from the pilot screenshots)

- Article text is justified with hyphenation from 40rem up, left-aligned below (justified text on phones left big gaps between words).
- The drop cap goes on the first paragraph with real text (at least 80 characters, not a bold line). The Markdown renderer marks it with class `lead`. It is sunk two lines with `initial-letter: 2`, with a float fallback.
- Scanned images (opening banners, inline Arabic/Persian text) use `mix-blend-mode: multiply` in light mode, so their white backgrounds take the paper tone. Covers don't.
- Category names written in capitals in the source ("KALBİN ZÜMRÜT TEPELERİNDE") are shown in title case. A category isn't repeated when it equals the section.

### Tokens

| Token | Light | Dark | Use |
|---|---|---|---|
| `--paper` | `#f5efe3` | `#1b1814` | page background |
| `--paper-2` | `#ebe3d3` | `#26211b` | Ölçü block, quiet panels |
| `--ink` | `#1f1b16` | `#ece4d4` | text |
| `--muted` | `#6e6457` | `#a99f8f` | authors, captions, meta |
| `--rule` | `#d8cdb9` | `#3b342b` | dividers |
| `--red` | `#b0101a` | `#e0464b` | accent: page boxes, section labels, links (masthead red `#F7040A`, deepened for contrast) |
| `--red-ink` | `#ffffff` | `#1b1814` | text on red |
| `--blue` | `#1c7bb0` | `#5fb3e3` | was the wordmark's drip; the logo now carries its own blue (`#0285e6`) |

- **Fonts** (self-hosted with @fontsource, SIL Open Font License):
  - Fraunces Variable for display: titles, contents, small caps labels (the masthead is the logo SVG).
  - Source Serif 4 Variable for text. Both cover Turkish.
- **Type scale**:
  - body 1.125rem (article body 1.2rem, line-height 1.62)
  - contents titles 1.15rem
  - "İçindekiler" clamp(1.9rem, 4.5vw, 2.6rem)
  - article title clamp(2rem, 6vw, 3rem)
  - small caps labels 0.85–1.05rem with 0.08–0.12em tracking
- **Layout**: page max 72rem, article column 44rem, 1rem side padding. Breakpoint 52rem for the two-column issue page.
- **Article body**:
  - text justified with `hyphens: auto` (Turkish, `lang="tr"`), first-line indent 1.5em, no space between paragraphs
  - red drop cap on the first paragraph
  - "* * *" separators drawn as ✻ ✻ ✻ in red
- **Signature elements**:
  - the masthead logo (red box, blackletter, blue drip), as on the covers
  - red page-range boxes in the contents, as in the 2006 print contents
  - the printed opening banner leading each article
