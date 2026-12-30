import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	// The site reads ../content (articles, indexes, images) at build time.
	server: { fs: { allow: ['..'] } },
	plugins: [
		tailwindcss(),
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},
			// Every page is prerendered to plain files that run on any static host.
			adapter: adapter(),
			// Root-absolute links ("/sayi/252/"): the site is served at the domain root, and 404.html is
			// served at whatever path was requested, where relative links would break.
			paths: { relative: false },
			// Recordings are served by the repositories `ses-1`, `ses-2`…, so they are missing from this build.
			prerender: {
				handleHttpError: ({ path, message }) => {
					if (!/^\/ses-\d+\//.test(path)) throw new Error(message);
				}
			}
		})
	]
});
