### Task: Site frame

**Status**
- [x] Done

**Story**
- 05-BROWSE.md

**Dependencies**
- 02-DESIGN-04-choose.md
- 00-SETUP-03-site_skeleton.md

**Goal**
- Build the frame every page sits in.

**Done When**
- [x] Header with the site name and navigation (Ciltler, Yazarlar, Konular, Ara)
- [x] Footer about the archive and its sources; 404 page
- [x] Responsive

**Notes**
- Header with wordmark, tagline and menu (Ciltler, Yazarlar, Konular; current section underlined). "Ara" joins with 06-SEARCH.
- Footer describes the archive; `404.html` (route `/404`, `trailingSlash: 'never'`) with root-absolute links (`paths.relative: false`).
