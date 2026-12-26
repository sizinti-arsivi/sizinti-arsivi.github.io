### Task: Search page

**Status**
- [x] Done

**Story**
- 06-SEARCH.md

**Dependencies**
- 06-SEARCH-01-pagefind_index.md

**Goal**
- Build the search page.

**Done When**
- [x] `/ara` with a search box, results (title, issue and date, excerpt) and filters
- [x] Styled in the chosen design; works on phone

**Notes**
- `/ara/`: the only page with JavaScript (`csr = true`); loads `/pagefind/pagefind.js` at runtime. Search box, Yıl/Konu/Yazar filters (filters alone also work), result count, title, issue · pages · author, excerpt, "Daha fazla göster".
- The query goes into the address (`/ara/?q=…`), so searches can be shared; a request counter stops older searches overwriting newer ones.
- "Ara" added to the menu.
