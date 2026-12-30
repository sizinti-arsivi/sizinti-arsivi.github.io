# **Requirements: Sızıntı Archive**

## **1. Who is this for?**

### 1.1 Primary user(s)

* **Reader**: former subscribers and anyone who wants to re-read or discover Sızıntı articles.
* **Researcher**: students, teachers and writers who need to find, cite or share specific articles.
* **Maintainer** (secondary): the project team, who add sources, correct metadata and attach audio.

### 1.2 Context

* Sızıntı was a monthly magazine on science, culture and faith, published from 1979 to 2016 (about 450 issues). It was closed in 2016 and its website is gone.
* What survives is printed issues and CD-ROM editions whose 2006 Windows reader doesn't run on phones or Macs, and only browses one CD at a time.

---

## **2. What problem do they have?**

### 2.1 User problem (plain language)

* "I remember an article from Sızıntı, but there is nowhere I can read it now. I can't search for it, and even if I found it I couldn't send anyone a link."

### 2.2 Concrete examples of the pain

* A reader remembers an editorial about Ramadan from the early 2000s. There is no searchable copy anywhere, so they can't find it.
* A teacher wants students to read an article on the human eye. There is no link to share.
* Someone owns the 21–25 CD but can't open it on their phone or Mac.

---

## **3. Core features (MVP)**

### 3.1 Core user capabilities

* Browse the archive by year and volume, with each issue's cover.
* Open an issue and see its contents the way the printed magazine listed them: in page order, with page numbers.
* Read any article in full, with its original images, author, category and date.
* Search the full text of every article, and filter by year, category and author.
* Browse all articles by an author or in a category.
* Share a permanent link to any issue or article.
* Read comfortably on phone, tablet and desktop.

### 3.2 Key user stories

* Reader can open a volume (e.g. Cilt 21, 1999) and see its 12 issue covers.
* Reader can open an issue and see its front and back covers and its table of contents in page order.
* Reader can read an article with its images, author, category, issue number and month/year.
* Reader can go to the next or previous article in the same issue.
* Reader can search all article text in Turkish and narrow results by year, category or author.
* Reader can open an author's page and see all of their articles.
* Reader can open a category page and see all articles in it.
* Researcher can copy a stable link to an article that will keep working.
* Reader sees "Yazarı bilinmiyor" on articles whose author isn't known yet.
* Maintainer can add a new source (another CD) and regenerate the site without hand-editing articles.
* Maintainer can correct metadata (issue, author, category, title) in one reviewable place, without changing the original text.
* Maintainer can list all articles with an unknown author, to research them.
* New owner can take over the whole project (code, content, images, hosting, domain) by following a handover document, without help from the original team.

---

## **4. Future Features (Out of Scope)**

### 4.1 Future user capabilities

* **Audio** (started 2026-12-30, with the rights holder's agreement): 176 articles can be listened to on their page. More recordings are added as they are found (`notes/audio.md`).
* **Tags** beyond the original categories (added by hand or generated).
* **Issues not on our CDs**: volumes 1–20 and issues from 2004–2016, once sources are found.
* Page-scan or PDF view of the printed issue.
* Downloading an issue as EPUB. (PDF: started 2026-12-29 for issues whose print PDF we have, see `docs/add-source.md`.)
* Accounts, bookmarks, comments.
* Corrections submitted by readers.
* English interface.

### 4.2 Nice-to-have ideas

* "This month, 20 years ago" on the home page.
* Related articles.
* Reading settings (font size, dark mode).
* Text for the 7 poems stored only as images (OCR or retyping).

---

## **Notes**

### Guiding principles

* **Faithful to the original**: article text stays as published. Corrections apply to metadata only, and every correction is recorded in one place.
* **Magazine character, modern reading**: a balance between the two.
  * From the magazine: covers as the main way in, issue contents organized by the magazine's own sections, a typographic identity in headings, images kept where the article placed them.
  * From a modern reader: a clean single reading column, generous spacing, mobile first, fast, no imitation of paper (no page-flip effects).
* **Transferable**: built to be handed over to the rights holder.
  * Everything lives in one repository under an organization account, not a personal one.
  * Content is in plain, open formats (text files and images), not locked into a tool or service.
  * The site runs on any static host. Hosting, domain and image storage can each change owner.
  * No secrets or personal accounts are baked into the code.
  * Building, deploying, adding a source and handing over are each documented step by step.
* **Static**: no server or database at runtime. It's cheap to host and easy to mirror.
* **Turkish interface**, since all content is Turkish.
* **Permanent URLs**, decided before launch and never changed after.
* **The whole run** (1979–2016, 449 issues) is in scope. Text exists for all of it.

### Delivery approach

1. **Pilot**: one issue end to end: data extracted and corrected, every page type working, review together.
2. **1979–2003** (issues 1–300): the same pipeline for the CD era. The CDs give text, page numbers and images; the EPUBs add authors and sections.
3. **2004–2016** (issues 301–449): from the EPUBs only. No page numbers; few images and no covers.

### Current sources

* **5 CDs**, volumes 1–25 (Feb 1979 – Jan 2004): 300 issues, 4,868 articles, page numbers, full images and covers, 107 scans of printed contents pages.
* **8 EPUBs**, Feb 1979 – Jun 2016: 449 issues, 6,928 articles. Same text as the CDs, plus real author names, clean sections and marked Ottoman words.
* Details and known data problems: `notes/sources.md`. Files and checksums: `sources/README.md`.

### Decisions

* **Look and feel**: a balance between the printed magazine and a modern reader (see guiding principles). The pilot will try two design directions for the issue and article pages; we pick one.
* **Unknown authors**: the 60 articles whose author IDs aren't in the database are marked as unknown for now. Their authors will be identified later by searching online.
* **Rights**: Çağlayan dergisi holds the rights; the project owner is contacting them. The project is prepared so ownership can be handed to them.
* **Pilot issue**: **252 (January 2000)**. It has a known data bug (the 522 typo), two poems stored as images, an Ölçü column and full covers, so it exercises the hard cases.

* **Domain**: the free GitHub Pages address (`sizinti-arsivi.github.io`) for sharing now. Çağlayan dergisi buys their own domain when they take over; links shared before then keep working.
* **Page numbers**: shown in each issue's table of contents and on each article as a range ("s. 2–6"), derived from where the next article starts.
* **Title typos**: The project owner decides each one (`notes/title-typos.md`). Article text isn't touched, except to put back letters destroyed by a broken encoding in the source files (approved 2026-12-29; `notes/sources.md`, "Damaged characters").

* **Authors**: where the EPUBs name an author for an article the magazine printed as "Sızıntı" or "* * *", show that author with the note "Dergide 'Sızıntı' imzasıyla yayımlandı" (or "imzasız"), so the printed byline is kept.
* **Ölçü**: shown on the issue page as its own block next to the covers, not in the page-numbered contents. Where it was printed is unknown.

### Open questions

1. **Where do the EPUBs come from?** They were generated from a website. If that site or its data is available, it may have the gloss definitions and the 2004–2016 images and covers.
2. **Yumpu**: are there more issues from the same uploader? Their scans could supply covers and page numbers for 2004–2016.

### Risks

* **Rights and legal**: going public before an agreement with Çağlayan dergisi risks a takedown, so the public launch should follow the agreement. Hosting jurisdiction should be settled with them. Expect the site to be blocked in Turkey.
* **Scale**: this CD alone has about 220 MB of images, and the full run would be several GB, which may not fit in git or on free hosting tiers.
* **Source quality**: missing authors and categories, inconsistent titles, mixed HTML styles. Each new CD may bring new problems.
