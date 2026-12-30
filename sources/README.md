# Sources

The original material the archive is built from. The files themselves are not in git (see below); this README and `manifest.json` record exactly what they are.

```
materials/        two folders above this repository, or where SIZINTI_MATERIALS points (paths.py)
  archives/       original files as received
  extracted/      one folder per archive, and the covers taken from PDFs
sources/          this folder
  extract.py      copies archives into materials/ and extracts them
  manifest.json   size, SHA-256 and file count of every archive
  *.csv           lists of the covers, PDFs and recordings
```

## Archives

| Archive | Size | SHA-256 | Extracted to | Contents |
|---|---|---|---|---|
| `SIZINTI -1-5.rar` | 155.5 MB | `b71d386e89b78a7e…` | `extracted/cd-01-05/` | 2,267 files, 252 MB |
| `SIZINTI - 6-10.rar` | 208.4 MB | `829efe334f2f07f5…` | `extracted/cd-06-10/` | 3,014 files, 312 MB |
| `SIZINTI - 11-15.rar` | 250.1 MB | `a7c7b4684b60b28d…` | `extracted/cd-11-15/` | 3,160 files, 349 MB |
| `SIZINTI - 16-20.rar` | 176.2 MB | `4a6be09fd12ad151…` | `extracted/cd-16-20/` | 3,366 files, 267 MB |
| `SIZINTI - 21-25.rar` | 244.1 MB | `8e103ece45837425…` | `extracted/cd-21-25/` | 3,112 files, 339 MB |
| `Sizinti_1979-1983.epub` | 46.6 MB | `aa460bddf8ffa47d…` | `extracted/epub-1979-1983/` | 1,960 files, 50 MB |
| `Sizinti_1984-1988.epub` | 73.6 MB | `206bda0a85081b76…` | `extracted/epub-1984-1988/` | 2,828 files, 78 MB |
| `Sizinti_1989-1993.epub` | 98.3 MB | `4e3583d480231109…` | `extracted/epub-1989-1993/` | 3,071 files, 104 MB |
| `Sizinti_1994-1998.epub` | 69.0 MB | `683361ebcf7b6376…` | `extracted/epub-1994-1998/` | 3,391 files, 75 MB |
| `Sizinti_1999-2003.epub` | 65.6 MB | `78e358b085e4536e…` | `extracted/epub-1999-2003/` | 2,923 files, 74 MB |
| `Sizinti_2004-2008.epub` | 9.7 MB | `08c96a4b3f94fb82…` | `extracted/epub-2004-2008/` | 1,191 files, 16 MB |
| `Sizinti_2009-2013.epub` | 26.0 MB | `fe3ab52d344265bb…` | `extracted/epub-2009-2013/` | 1,984 files, 32 MB |
| `Sizinti_2014-2016.epub` | 9.4 MB | `28356d0b007ebe22…` | `extracted/epub-2014-2016/` | 664 files, 12 MB |
| `covers-2004-2016.zip` | 5.1 MB | `ea6044c8a74c81ab…` | `extracted/covers-2004-2016/` | 141 files, 5 MB |

Total: 1.03 GB of CD archives, 0.40 GB of EPUBs. What's inside each, and the known data problems: `notes/sources.md` in the private repository `workspace`.

## Covers 2004–2016

`extracted/covers-2004-2016/`: front covers of 140 of the 149 EPUB-only issues (`<issue>.webp`), recovered by the project owner via the Wayback Machine from sizintiarsiv.com, the site the EPUBs were made from. `index.csv` (a copy of `covers-2004-2016.csv`, kept in git) lists each image's source address, width and a quality note: 74 usable or large, 33 tiny thumbnails, 33 tilted product photos. No back covers were found. The pipeline uses them as front covers and lists the weak ones in `content/reports/to-recover.md`. In the private release as `covers-2004-2016.zip`.

## Covers from PDFs

`extracted/covers-pdf/<issue>-front.png` and `-back.png`: the first and last pages of each PDF in `printed-pdfs.csv`, at 150 dpi, without the white edge some have. Made by `add_pdf.py`; run it again on the PDF to recreate them.

## Covers found on their own

`extracted/covers-found/<issue>-<side>.png`, listed with their addresses in `covers-found.csv` and made by `add_cover.py`: from the old website's flipbook and cover zips, found via the Wayback Machine. Used where the issue has no PDF. The originals are in `archives/print-2004-2016/` (`flipbook/`, `artwork/`).

## Re-extracting

```
python3 sources/extract.py "/mnt/c/Users/<you>/Downloads"
```

- The CD archives are RAR. Linux's libarchive 3.7 fails on them with a CRC error, but Windows' built-in `tar.exe` (libarchive 3.8) reads them. The script pipes `tar.exe` into Linux `tar`, so it needs WSL.
- EPUBs are ZIP files and extract with Python's `zipfile`.

## Why not in git

- GitHub rejects files over 100 MB (`SIZINTI - 11-15.rar` is 250 MB), and repositories should stay under about 1 GB. These archives total 1.4 GB.
- Git LFS on a free plan allows 1 GB of storage and 1 GB of downloads a month. A single clone would use most of that.
- **Where they are**: release **v1** of the private repository **`sizinti-arsivi/sources`**. Release assets can be up to 2 GB each, cost nothing, move with the organization at handover, and stay private while the site repository is public.
- GitHub turns spaces in asset names into dots, so the CD archives are attached without spaces: `SIZINTI-01-05.rar`, `SIZINTI-06-10.rar`, `SIZINTI-11-15.rar`, `SIZINTI-16-20.rar`, `SIZINTI-21-25.rar`. Same files, same checksums; `extract.py` accepts both names.
- To get them: `gh release download v1 -R sizinti-arsivi/sources -D <folder>`, then `python3 sources/extract.py <folder>`.
