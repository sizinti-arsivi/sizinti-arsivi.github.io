### Task: Direction A: print character

**Status**
- [x] Done

**Story**
- 02-DESIGN.md

**Dependencies**
- 02-DESIGN-01-references.md
- 01-IMPORT-06-write_content.md

**Goal**
- Mock a direction that leans on the printed magazine.

**Done When**
- [x] Static mock of issue 252's issue page and one article page ("Ben Hasan'ın Böbreğiyim"): covers prominent, display serif, page numbers visible
- [x] Works at 375 px and 1280 px, light and dark
- [x] Viewable in a browser

**Notes**
- Built as real SvelteKit pages instead of a static mock: `/tasarim/a/sayi/252/` and its 16 articles (plus the Ölçü), from `content/`.
- Light and dark via `prefers-color-scheme`; layout checked in the built HTML/CSS, not yet looked at in a browser by Claude (no browser here).
