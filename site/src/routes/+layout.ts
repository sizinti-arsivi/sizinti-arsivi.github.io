// The whole site is static: every page is generated at build time.
export const prerender = true;

// Pages are written as /path/index.html, which every static host serves for /path/.
export const trailingSlash = 'always';

// Plain HTML and CSS: no framework JavaScript is shipped. A page that needs it (e.g. search)
// sets `csr = true` for itself. The cover popup works without it (#lib/components/CoverDialog.svelte).
export const csr = false;
