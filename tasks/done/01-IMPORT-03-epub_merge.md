### Task: Merge EPUB data

**Status**
- [x] Done

**Story**
- 01-IMPORT.md

**Dependencies**
- 01-IMPORT-01-read_cd.md

**Goal**
- Add author, section, printed byline, republication note and gloss list from `epub-1999-2003`.

**Done When**
- [x] "Ocak 2000" parsed from `toc.ncx`; all 15 articles matched by month and normalized title. The Ölçü has no EPUB counterpart and keeps its CD data
- [x] "Bir Sorgulama", "Sır Burcu" and "SAMT" get author M. Fethullah Gülen with byline "Sızıntı"
- [x] Section labels set (BAŞYAZI, KALBİN ZÜMRÜT TEPELERİ…); `glosses` map filled from the EPUB's gloss spans
- [x] `sources` records which source each merged field came from
