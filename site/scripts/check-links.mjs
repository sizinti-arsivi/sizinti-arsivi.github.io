// Checks that every internal link and image in the built site points to a file that exists.
// Usage: node scripts/check-links.mjs [build dir]   (npm run check:links)
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, posix, relative } from 'node:path';

const root = process.argv[2] ?? 'build';
const pages = [];
(function walk(dir) {
	for (const name of readdirSync(dir)) {
		const p = join(dir, name);
		if (statSync(p).isDirectory()) walk(p);
		else if (name.endsWith('.html')) pages.push(p);
	}
})(root);

/** URL path → file in the build: "/sayi/252/" → sayi/252/index.html. */
function target(urlPath) {
	const clean = decodeURIComponent(urlPath.split(/[?#]/)[0]);
	const file = join(root, clean);
	if (clean.endsWith('/')) return join(file, 'index.html');
	if (existsSync(file) && statSync(file).isFile()) return file;
	return existsSync(join(file, 'index.html')) ? join(file, 'index.html') : file + '.html';
}

const broken = [];
let checked = 0;
for (const page of pages) {
	const html = readFileSync(page, 'utf8');
	const pageUrl = '/' + relative(root, page).split('\\').join('/').replace(/index\.html$/, '');
	for (const [, attr, value] of html.matchAll(/\s(href|src)="([^"]*)"/g)) {
		if (!value || /^(https?:|mailto:|tel:|data:|#|javascript:)/.test(value)) continue;
		if (/^\/ses-\d+\//.test(value)) continue; // recordings are served by the repositories `ses-1`, `ses-2`…, not by this build
		const urlPath = value.startsWith('/') ? value : posix.join(posix.dirname(pageUrl + 'x'), value);
		checked++;
		if (!existsSync(target(urlPath))) broken.push(`${relative(root, page)}: ${attr}="${value}"`);
	}
}

console.log(`${pages.length} pages, ${checked} internal links checked`);
if (broken.length) {
	console.error(`${broken.length} broken:\n` + broken.map((b) => `  ${b}`).join('\n'));
	process.exit(1);
}
console.log('no broken links');
