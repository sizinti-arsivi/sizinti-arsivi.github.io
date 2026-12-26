### Task: Site skeleton

**Status**
- [x] Done

**Story**
- 00-SETUP.md

**Dependencies**
- 00-SETUP-01-init_repo.md

**Goal**
- Create the SvelteKit app with static output and the styling stack.

**Done When**
- [x] `site/` with SvelteKit 2, Svelte 5, `adapter-static`, `prerender = true` at the root
- [x] Tailwind CSS 4, daisyUI 5 and `@tailwindcss/typography` working on a placeholder page
- [x] `<html lang="tr">`
- [x] `npm run build` produces `site/build/index.html`; `npx svelte-check` passes
