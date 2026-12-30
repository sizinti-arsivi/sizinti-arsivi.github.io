# Sources

Inventory of the source material we have, and what we learned about it. Files live in `sources/` (see `sources/README.md`).

## Overview

| Source | Covers | Text | Page numbers | Images | Authors |
|---|---|---|---|---|---|
| 5 CDs (`cd-01-05` … `cd-21-25`) | volumes 1–25 = issues 1–300 = Feb 1979 – Jan 2004 | ✅ original | ✅ | ✅ full set, incl. covers | partly ("SIZINTI" byline, some IDs missing) |
| 8 EPUBs (`epub-1979-1983` … `epub-2014-2016`) | Feb 1979 – Jun 2016, 449 issues | ✅ identical to CDs for 1979–2003 | ❌ | partial; covers only to 2003 | better (real names) |

**Volumes run February → January** (cilt 1 = Feb 1979–Jan 1980; issue 252 = Jan 2000). The EPUBs are split by calendar year instead.

## CDs: volumes 1–25

All five CDs have the same structure and database schema (8 tables). Totals: 300 issues, 4,868 articles, 10,107 image references in article text.

| CD | Volumes | Issues | Articles | No page | Unknown author IDs | Ölçü | Contents scans |
|---|---|---|---|---|---|---|---|
| cd-01-05 | 1–5 | 60 | 734 | 56 | 0 | 34 | 12 |
| cd-06-10 | 6–10 | 60 | 1,048 | 55 | 0 | 55 | 12 |
| cd-11-15 | 11–15 | 60 | 1,031 | 48 | 0 | 49 | 35 |
| cd-16-20 | 16–20 | 60 | 1,061 | 60 | 0 | 60 | 24 |
| cd-21-25 | 21–25 | 60 (+1 typo) | 994 | 61 | 60 | 60 | 24 |

- **Contents scans** (`resimler/<vol>/<n>/içindekiler.jpg` or `icindekiler.jpg`): 107 scans of printed contents pages, with titles, authors and page numbers. Checked for issue 277: the database matches the printed page exactly (titles, order, page numbers).
- **Ölçü is not in the printed contents** (checked on 277), and not on the back cover. It was most likely printed on an inside cover. That's why it has no page number.

### Files (each CD)

| Path | What |
|---|---|
| `SIZINTI.exe` | 2006 Windows reader app (autorun) |
| `sizinti.mdb` | Access DB, all text and metadata for that CD |
| `resimler/<vol>/<issue>/` | article images, covers (`1.jpg` front, `2.jpg` back), contents scans |
| `resimler/*.jpg` | UI backgrounds and logos of the old app |
| `ses/` | intro video and music of the old app |
| `yardim.chm` | help file of the old app |

### Database tables

Row counts are for cd-21-25; the other CDs are the same shape.

| Table | Rows | Notes |
|---|---|---|
| `yazilar` | 994 | articles of this CD's volumes |
| `sayilar` | 300 | issue list for volumes 1–25; front/back cover paths (`ONKAPAK`, `ARKAKAPAK`) |
| `ciltler` | 25 | volume → year (cilt 1 = 1979) |
| `yazarlar` | 968 | authors for the whole series (968–969 on every CD); no bios |
| `kategoriler` | 48 | two levels: 18 top-level, 30 under `KONULAR` (via `ust`) |
| `resimler` | 1,487 | volume-level images for volumes 1–25 |
| `Hakkinda` | 1 | "About" HTML (publisher address etc.) |
| `Paste Errors` | 19 | leftover from an old import; ignore |

`yazilar` columns: `ID, YAZAR, USTMENU, SAYFA, KATEGORI, SAYI, AY, YIL, BASLIK, FON_RESMI, METIN, SES, CILTNO`.
- `SAYFA` is the printed page number. Ordering by it gives the printed table of contents (0 = unknown, i.e. Ölçü).
- `USTMENU` is the section (Başyazı, Şiirler, Ölçü, Yazarlar, Konular). It's empty for all of volume 21, so sections can't be relied on.
- `kategoriler` top level (`ust = 0`) mixes real sections (BAŞYAZI 1, ŞİİRLER 3, ÖLÇÜ 4, KONULAR 5) with topics that belong under KONULAR (e.g. Din Ve Ahlâk 44, Biyoloji, Matematik, Sağlık).
- Article IDs are unique within a CD, not across CDs (the same ID can appear on two CDs).

### Content (cd-21-25)

- 60 issues, 14–19 articles each, about 1.2M words.
- Front and back covers present for all 60 issues.
- Biggest categories: Edebiyat 269, Tıp 118, Ölçü 60, Biyoloji 56, Kalbin Zümrüt Tepelerinde 51.
- Text (`METIN`) is HTML: ~780 articles use `<br>` only, ~210 use `<p>`, 22 have `<font>`, 1 is Word HTML.
- 2,198 image references; mixed `\` and `/`, mixed case (`Resimler/` vs `resimler\`).

### Data problems (cd-21-25)

| Problem | Records |
|---|---|
| Issue typo 522 → should be 252 | article 5368 "Ölçü veya Yoldaki Işıklar" (252 has no other Ölçü) |
| Author ID missing from `yazarlar` | ID 4 (21 articles, incl. all 12 "Diyalog Köşesi"); IDs 158–184 (39 articles). Missing on every CD, and the EPUB has no author for them either |
| Category ID missing from `kategoriler` | IDs 56, 57, 60, 61, 62, 64, 65, 67 (14 articles, issues 253–274) |
| Duplicate article | "Damlalar" in issue 283: IDs 190 and 569, identical text |
| Stray record | ID 571 "uıo", issue 277, page 555: a copy of "Hisablaşma" (issue 25 Başyazı, cd-01-05 ID 572). Its image path `resimler/3/1/3.jpg` is volume 3, issue 1 = issue 25 |
| Poems stored only as images | IDs 3686, 3717, 3737, 3750, 3800, 3844, 3847 (no searchable text) |
| Title typos and inconsistencies | see `notes/title-typos.md` (decided) |
| Fake nulls | `SES` holds the string "NULL" in 957 rows |
| Missing audio | 33 Başyazı articles reference `MM_VV.mp3` (e.g. `01_22.mp3`); no MP3s on the CD |

### Data problems (all CDs, found in the rollout)

The other four CDs are cleaner: all 300 issues have articles and both covers, no wrong issue numbers, no missing author or category IDs outside volumes 21–25, and >99% of articles match an EPUB entry. Problems found (decisions: `notes/title-typos-1979-1999.md`):

| Problem | Records |
|---|---|
| Author ID 0 is "." on every CD | 2 articles (cd-11-15 5218, cd-16-20 4565): treated as no author |
| Articles without a title | 32, mostly the "Kitaplar" page; the EPUB titles them with their category name ("Kitaplar", "Bulmaca", "ŞİİRLER") |
| Same article entered twice | 7 pairs (e.g. issue 31 Ölçü: 5243 is a scanned copy with OCR errors). The EPUB has only one copy |
| Wrong text under a second title | 7 pairs: two articles share one text, the other's text is missing. Same in the EPUB, except "Aşk" (issue 151) |
| Article filed under the wrong section | cd-11-15 1028 "Sizden Gelenler" (issue 136) has category ÖLÇÜ; the other 22 are Edebiyat |
| A book review titled "Ölçü veya Yoldaki Işıklar" | cd-11-15 985, issue 134 p. 82: not the Ölçü block; the EPUB credits it to M. Fethullah Gülen |
| Garbled tag names | cd-21-25, 14 articles: `<±Ğ>` = sup, `<±Ñ ±Ò="…">` = word with gloss, `<±Ó>` = table, `<±Î>` = line break. The EPUB shows them as text |
| Letters lost to a broken encoding | issue 257 (cd-21-25 and the EPUB) and ~80 others: see "Damaged characters" below |
| Missing images | ~20 references: most point to Word temp files on the typist's PC (`file:///C:\DOCUME~1\…\clip_image001.gif`), never on the CD; a few path typos are handled by the importer |
| Title typos | ~125 across volumes 1–20, see the decision note |

**What the sources can't give us** (missing images, texts only as images, unknown authors, missing titles, categories, page numbers, covers) is listed per issue and page in `content/reports/to-recover.md`. The pipeline regenerates it after every import. Printed copies of all issues are available, so each row can be checked against print and corrected later through `pipeline/fixes.yaml`.

IDs 5193–5260 on cd-01-05 and cd-06-10 look like a later batch re-entered from scans: several duplicate an earlier record.

### Reading the DB

- Python `access-parser`: works; numeric columns come back as 17-byte raw values (`int.from_bytes(b[13:17], 'little')`), some others as strings with a trailing dot (`'252.'`).
- Node `mdb-reader`: also works, cleaner types. Used only for quick checks.

## EPUBs: 1979–2016

- 8 files, generated 2026-10-26 with Ebook-lib (Python) **from a website**: the article HTML still carries that site's Tailwind classes (`prose`, `max-w-[43rem]`, `--color-ink-muted`). **Origin: very likely sizintiarsiv.com** (found 2026-12-26): its issue pages (`sizintiarsiv.com/tr/sayilar/2004-02`, title "Sızıntı Dergisi Şubat 2004 – Sayı 301, Cilt 26") use the same `--color-ink-muted` token.
- Structure: `EPUB/toc.ncx` lists issues ("Ocak 2000" → `sayi_2000_01.xhtml`) and their articles (`yazi_00001.xhtml`…), images in `EPUB/images/<md5>.jpg`.
- Issue page: cover image (1979–2003 only) and the list of article titles.
- Article page: `<h1>` title, `<header>` with "Author · Section" and sometimes "Bu yazı Ocak 2014 sayısında yeniden yayımlandı." (republication links), then `#article-body`.

| EPUB | Issues | Articles | Covers |
|---|---|---|---|
| 1979–1983 | 59 (from Feb 1979) | 722 | 59 |
| 1984–1988 | 60 | 1,046 | 60 |
| 1989–1993 | 60 | 1,030 | 60 |
| 1994–1998 | 60 | 1,058 | 60 |
| 1999–2003 | 60 | 996 | 60 |
| 2004–2008 | 60 | 773 | 1 |
| 2009–2013 | 60 | 877 | 0 |
| 2014–2016 | 30 (to Jun 2016) | 426 | 0 |
| **Total** | **449** | **6,928** | |

Compared with cd-21-25 (issue 252 article by article, and 990 of 994 articles matched by month and title):
- **Text is identical.** The source site was built from the same CD databases, including their typos ("Süşmanlar", "uıo") and the missing 522 Ölçü.
- **Authors**: the CD's "SIZINTI" byline becomes **M. Fethullah Gülen on 160 articles** (29 stay "Sızıntı"). The 60 unknown-author articles have no author in the EPUB either.
- **The same person under several names** (S. Senih / Safvet Senih, Selim / Salim Aydüz): decided in `notes/author-names.md`. The CDs and EPUBs share these variants; only the printed banners and bylines settle them.
- **Sections** are clean labels (BAŞYAZI, KALBİN ZÜMRÜT TEPELERİ, Edebiyat…).
- **Glosses**: Ottoman words are marked `<span class="gloss" data-gloss="meşakkat">`, but the definitions are **not** in the EPUB.
- **Images**: same resolution, but small graphics are dropped (e.g. 150×27 title strips), and the poem stored as an image ("Sır Burcu") is **missing**.
- **No page numbers.** Ölçü is always listed last, probably just because those records were entered last (highest IDs).
- **Article order is the printed order**: in 103 sampled issues of 1979–2003, the EPUB order matched the CD page numbers every time (Ölçü aside).
- **Header line structure**: `Author<span> · Title</span><span> · </span>Section`. Six headers have only "Author · Title" and six only a name; splitting the text on "·" read those titles and names as sections, which made bogus topics ("Prof. Dr.", "Talha Turgut") for 11 articles of 2000–2002. The pipeline now reads the structure.

### 2004–2016 (EPUB only, found while starting the rollout)

- All 149 issues are there: 2,061 articles, 10–18 per issue, with authors, titles, sections and glosses.
- **No covers** (the EPUBs' `cover.jpg` is the e-book's own cover) and **no Ölçü**. If Ölçü was still printed, only the paper copies have it.
- **Images**: 1,559, all present in the files, but **2007 has one image for the whole year**: that year's images were lost on the source site.
- **Text** is flat: paragraphs, gloss spans, a few bold or italic words. Subheadings are plain paragraphs, and the print hyphenation survives ("ka-ranlık"). Kept as is.
- Titles have spacing quirks ("Kucakta ?", "Sayı : Pi", "(Şubat 2004)" after a recurring column name). Decided 2026-12-26: a space before "?" stays as printed; the existing colon rule still applies.
- Covers: a list from the project owner (`sizinti-covers-2004-2016.csv`, 2026-12-26) points to front covers for 140 of the 149 issues on `cdn.sizintiarsiv.com/archive/wayback/<issue>/kapak-on-<width>.webp`, apparently recovered via the Wayback Machine. Real covers (masthead, month box, contents, the cover verse); the month and issue printed on 8 legible samples match. Quality: 74 usable or large (440–1,278 px), 33 tiny thumbnails (100–170 px), 33 tilted 3D product mock-ups (247 px); 9 missing; no back covers. Other leads in the list: Yumpu scans, a Kitantik seller photo, a blog GIF. The project owner recovered them via the Wayback Machine (the site is down for them); the CDN addresses still answered on 2026-12-26. **Used as front covers** (decided 2026-12-26); the weak ones are on the to-recover list. The 33 tilted product photos all share one mock-up template (247×230 px); the pipeline straightens them geometrically (`pipeline/src/sizinti/covers.py`, a perspective transform from fixed corners), so every pixel stays the photo's own. **AI redraws are not used** (decided by the project owner, 2026-12-26): Gemini "fixes" of the covers, even when given each issue's real article titles, invented the verses and parts of the contents lists and month boxes ("NART 2014", "Aylık İlim Kültür Sergisi", "menhelü'l-azbi'i-mnurid", "dalgalanışur"). The covers stay the original photos, straightened where tilted, until scans from the paper copies replace them. The fgulen.com gallery is not covers (see below).

## Damaged characters

Found from a reader's-eye report ("felsef"" in issue 257) and a scan of every unusual character in the archive. The project owner approved repairing them all (2026-12-29). Rules: `damaged_letters` in `pipeline/fixes.yaml`, each limited to its issues; the Symbol font is handled in `markdown.py`. These are not typo corrections: the magazine printed the characters correctly.

| Damage | Issues | Repair |
|---|---|---|
| Mac text read as Windows text: "î" → `"`, "Â" → "å", "…" → "É" | 257 (both sources) | 172 "î" in 90 listed words; each of the 460 quotation marks was read in context, real ones kept |
| Symbol font dropped by the import: "p" for π, "a b g" for α β γ, "Ö" for √, "¥" for ∞, "@" for ≅, "m" for μ | 22, 44, 104, 166, 185, 222, 224, 246 (CDs) | translated by the converter |
| UTF-8 read as Western text ("AndrÃ©", "Âº"), Windows quotes and dashes as control characters | 24 issues, 301–342; most in 301 | decoded |
| Turkish letters read as Western ("Ýstanbul", "Þifa") | 333, 338, 340 | decoded |
| Apostrophes, quotes and dashes turned into "?" | 310, 345, 346, 394, 400, 402; number ranges in 346, 400–402 | "Hürriyet" (345) and "Tevhid" (400) follow their first printings in 191 and 238; the rest read one by one |
| Visible soft hyphens ("yön¬len¬di¬ril") | 137, 371, 430 | removed |
| "A&M;", "&sid;=4": a semicolon added by the source site | 23 issues, 310–438 | removed |
| A garbled copy of a phrase in front of the intact one | 391, 397, 400 | garbled copy removed |
| A stray `"` in front of the article, never closed (in two articles of 360, a real opening quote doubled) | 359 (5 articles), 360 (8), 361 (5) | removed (approved 2026-12-30). The PDFs of 359 and 360 don't have it; 361 has no PDF, so its five are on the to-recover list |
| Single letters ("Güne§", "v€taarruz", "d?n?") | 24 issues | restored where only one reading is possible |

- In issue 257, "ålu İmran" decodes to "Âlu İmran"; changed to "Âl-i İmran", the magazine's usual form, at the project owner's request.
- **Not recoverable** (on the to-recover list): three characters in issue 303 (shown as "�"), verse endings in the Akif article of 310, a sign in 48. To be read from the printed copies.
- Confirmed by the project owner: "ml£imdu" = "malûmdu" (88), "sh£4-67" = "sh. 64-67" (118).

## Covers and Ölçü

Cover texts are quotations, not the Ölçü column. Checked on 8 covers or wallpapers:

| Cover | Text | Source |
|---|---|---|
| 252 front (Jan 2000) | "Ölümsüz ruhlar, her mevsimde canlılığını korur…" | Gülen Başyazı "Ölümsüz Ruhlar", Mar 1982 (also one of the aphorisms in 252's Ölçü) |
| 252 back | "Yer yer yuvalarını sarsıp geçen açlıklar…" | Gülen Başyazı "İmtihan", Jul 1982 |
| 277 front (Feb 2002, anniversary) | "Sıza sıza göl olur / Akar akar yol olur…" | the magazine's motto verse; also quoted in "13. Yıla Girerken" (Feb 1991) and "Sızıntı 14 Yaşında" (Feb 1992) |
| 277 back | "Sinelerde koklanıp okşanacak tomurcuk…" | not found in any article |
| 388 front / back (May 2011) | "Onu ele geçirme peşinde ziftli eller…" / "Canları dişte zamana karşı yarıştılar…" | not found |
| 326 wallpapers (Mar 2006, fgulen.com) | "İçiyorsan onu, tetiği çekmişsin bile…" / "Varolmak için…" | not found |

- Ölçü records hold 4–6 aphorisms each, more than a cover carries. Only one cover line matched an Ölçü aphorism. Where Ölçü was printed is still unknown (not in the printed contents of 277, not on its covers).
- Ölçü exists only in 1979–2004 (none in the 2009–2016 EPUBs or in the May 2011 scan).
- Cover texts only exist inside the cover images; capturing them (OCR or by hand) would make them searchable.
- Pagination: 2002 issues are numbered per issue (277: pages 2–49); by 2011 pages run continuously through the volume (388's editorial starts on page 158).

## Printed bylines

- The printed contents credit the Başyazı to **"Sızıntı"** (issue 85, Feb 1986; issue 325, Feb 2006), and Kalbin Zümrüt Tepelerinde to **"* * *"** (325).
- The EPUBs' "M. Fethullah Gülen" for these is an attribution added later, not what was printed.

## Yumpu: page-by-page scans

- May 2011, issue 388 — https://www.yumpu.com/tr/document/read/51435093/mays-2011-sznt/1 (52 pages: cover, content pages from p. 158, ads, back cover).
- Feb 2006, issue 325 — https://www.yumpu.com/tr/document/read/9476202/kapak-ve-reklamlarqxd-sznt (52 pages despite the name "kapak ve reklamlar"). Cover; Başyazı on p. 2; contents page at the back with page numbers 2–46, including a "Bulmaca" page; full-page verse fillers inside (e.g. "Dünya ve Adam" next to the end of an article on p. 8); ad; back cover with text. No Ölçü.
- The HTML pages block scripts (HTTP 202 bot check), but page images load directly: `https://img.yumpu.com/51435093/<page>/<size>/mays-2011-sznt.jpg`, sizes up to `1000x1280`.
- Could supply what the EPUBs lack for 2004–2016: covers, page numbers (printed in page footers), and the real layout as a design reference. Not yet known how many issues are on Yumpu.
- The EPUB's May 2011 issue has 14 articles, no cover, no Ölçü.

## fgulen.com gallery

- `https://fgulen.com/images/tr-TR/gallery/sizinti-<year>/<issue>_<n>_1280x1024.jpg`: landscape wallpapers (875×700) made from cover artwork, not cover scans. Partial: 289, 301, 313 and 326 exist; 325, 337, 362 and 445 don't.
- Checked again 2026-12-26 when looking for 2004–2016 covers: images exist for 2003–2009 (one probe per year), none for 2010–2016 under this name. They are **not the issue's covers**: the three "290" images (a caveman and a businessman, a spider web, a key, each with a verse) don't match issue 290's front or back cover from the CD. Probably inside-cover art or website wallpapers; the number may not even be the issue. **Not used as covers** (decided with the project owner). They might hold Ölçü-like verses for 2004–2009; not pursued.

## Audio

Surveyed 2026-12-29: `notes/audio.md` (what exists, what is missing) and `notes/audio.csv` (each recording and its article).

- The magazine's own files were at `cdn.sizinti.com.tr/ses/<issue>/<number>.mp3` (whole issues as `<issue>.zip`), before that at `www.sizinti.com.tr/sesler/<issue>/`. The `cdn` host is gone.
- The domain sizinti.com.tr still resolves; who runs it now is unknown, so don't use or link it.
- The CD field `SES` of volumes 21–25 names 33 editorial recordings (`MM_VV.mp3`) that are not on the CD.
- Listing SoundCloud works with `yt-dlp --flat-playlist -J <url>` (the pages need JavaScript).

## Printed issues as PDF (2004–2016)

Found in the Wayback Machine by the project owner, 2026-12-29 (list in `notes/audio.md`): issues 355, 359, 360, 363, 393, 400, 401, 402 and 435. On 2026-12-30: 430 from silo.tips, a site that re-hosts PDFs, 325 and 388 from Yumpu (page images, 1400 px wide, put into one PDF; no text layer), 396 from Scribd (text layer; our texts match it). Kept in `sources/archives/print-2004-2016/` (gitignored).

- All opened: 52 pages including covers, real text layer (not 325 and 388), printed page numbers, A5-like page (567×794 pt).
- They have what the EPUBs lack: page numbers, back covers, images, printed bylines, and front covers of about 760–1180 px (before, issue 400 had only a 100 px thumbnail).
- **Offered for download on the issue page** (decided by the project owner, 2026-12-29), listed in `sources/printed-pdfs.csv`. Steps: `docs/add-source.md`.
- **Both covers come from the PDF** (decided by the project owner, 2026-12-29): the first page replaces the weak recovered front cover, the last page is the back cover. Each back cover has the logo, a verse or short text, the barcode and a DPP number ending in the issue's year and month (`112491-2012/05`), which `sources/add_pdf.py` checks.
- **Read and compared with the EPUBs, 2026-12-30** (decided by the project owner; `printed:` in `pipeline/fixes.yaml`). The contents page is PDF page 50 of 52 in all nine.
  - Page numbers for all 127 articles. The EPUB order was wrong in three issues, two neighbouring articles each: 355 (Rousseau before Kalak), 359 (Dokunmanın Esrarı before Gurbet), 393 (Reklâmlar before Kitaplık).
  - Wrong or incomplete in the EPUB: two authors (393 Şafak Öztürk, not İbrahim; 360 Dr. Enis Türker, not Enis Türk), one column credited to "Sızıntı" (355 Sağlık-Bilim-Teknoloji: İ. Hakkı İhsanoğlu, with Yusuf Demir and S. Rıza Sayın), one name (Vitaliy İ. Şeremet), academic titles, eight titles. So other 2004–2016 issues will have such mistakes too.
  - All nine editorials are signed "Sızıntı" in print, "Derin Tasa" (393) and "Babama" (392) "* * *".
  - No Ölçü veya Yoldaki Işıklar in any of them.
  - **Printed, but not in the EPUBs**: "Damlalar" (readers' poems and short pieces, four pages, in all nine), the puzzle page (eight), "Sorularla Osmanlı" (435), and eight boxes set on other articles' pages, "Tarihte Bu Ay" and "Kitaplık" (355, 359, 360, 363). Only 449 has a "Damlalar" in the EPUBs, so it is probably missing from the other issues of 2004–2016 as well.
  - The article text agrees with print almost word for word in 359, 360, 400, 401 and 402. In 435 it was scanned: about 30 wrong words, listed on the to-recover list. The text layer of 355's PDF is damaged, so its text could not be compared.
  - Print disagrees with itself (contents page / article page), left as they are: 360 "Hücrelerdeki / Hücredeki Dinamik Programlar", 360 "Kendi / Kendisi Küçük Vazifesi Büyük", 363 "Muvakkat Fırtınalar (ve) Daimî Meltemler", 402 "Haset / Hasetlik Duygusu ve İnsan".
  - 400 prints an apology for 397 "Osmanlı'da Ehl-i Beyt Sevgisi" (Seyyid and Şerif were swapped); our text has the corrected version.
- **430 (Kasım 2014)**, read 2026-12-30: page numbers for all 14 articles, both covers, the editorial signed "Sızıntı", İhsan Köse now "Prof. Dr.", no Ölçü. The article text agrees with print. **A whole article is missing from the EPUB**: "Sinemamızda Aşağılanan Dinî İsimler" by Dr. Mehmet Akif Enderun (pp. 477–479). Added from the PDF (decided by the project owner, 2026-12-30), with its two charts, without the pull quotes and the photo; every line was checked against the PDF's text. Also missing are the "Damlalar" (514–517). "Çelişki" is signed "Dr. Tarık Karaçokak", the same person as Sinan Tarık Karaçokak.
- **325 (Şubat 2006)**, read 2026-12-30: page numbers for all 13 articles; "Osmanlı Barışı" comes before "Esmâ-i Hüsnâ"; academic titles of İhsan Ömeroğlu and B. Mümtaz Aydın; the editorial is signed "Sızıntı", "Esmâ-i Hüsnâ" "* * *"; no Ölçü. Not in the EPUB: the puzzle, "Sağlık-Bilim-Teknoloji" (pp. 44–45) and the "Damlalar". The text was not compared, as the PDF has none.
- **388 (Mayıs 2011)**, read 2026-12-30: page numbers for all 14 articles; "Sağlık-Bilim-Teknoloji" is by Prof. Dr. İ. Hakkı İhsanoğlu (with Doç. Dr. Yunus Demir and S. Rıza Sayın), not İbrahim Özbek as in the EPUB; İhsan Köse and Hasan Aydınlı are "Doç. Dr."; the editorial is signed "Sızıntı", the poem "Zulm ile Âbâd Olanlar" "* * *"; no Ölçü. Not in the EPUB: the puzzle and the "Damlalar". The text was not compared.
- Four articles of 2015 named their author in their own first line: "Sorularla Osmanlı" in 439, 442 and 443 (Murat Duman), "Ruh ve Ötesi - 5" in 439 (M. Fethullah Gülen; the EPUB had it twice, once empty).
- **Page images of the online flipbook** (Wayback Machine, 2026-12-29): issue 416, both covers and pages 38–46 and 49–51; cover thumbnails (142×200 px) of 408, 415, 421, 425 and 434. The large images lack the text the flipbook drew on top: on 416 the front cover has no month and no verse, the back cover's verse is barely visible, and the pages have no text or page numbers. Used (decided by the project owner, 2026-12-29): only the back of 416, with a note under the cover. Kept in `sources/archives/print-2004-2016/flipbook/` (gitignored).
- **Zips on the old site (`dosya.sizinti.com.tr/dosyalar/<issue>.zip`, `cdn.sizinti.com.tr/dosya/<issue>.zip`) are the designers' raw cover artwork**, not the issue. Opened: 392, 393, 396, 397, 398, 399, 400, 405, 408, 415, 421, 425, 434 (kept in `sources/archives/print-2004-2016/`). Each has the front and back cover as picture and verse only, without logo, month, titles or barcode, and two or three more pictures with a verse (`rd01`…) whose place in print is unknown. 408, 415, 421, 425 and 434 also have the complete front cover (`ön kapak - tümü`), which is used. The back cover artwork is the printed back cover before the logo, barcode and price were added (400: same picture and verse as in the PDF). **Back covers without the logo are used, with the note "logosu ve barkodu eksik"; front covers without it are not** (decided by the project owner, 2026-12-30).
- The PDF of 381 and the recording 5940 are gone from the Wayback Machine (404).

## Not yet found

- The website the EPUBs were generated from, and its gloss definitions.
- Covers and full images for 2004–2016.
- Page numbers for 2004–2016.
