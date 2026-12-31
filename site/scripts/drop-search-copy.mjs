// Remove the hidden ASCII copy of the text from the article pages, once Pagefind has indexed it.
// Only our own search needs it (src/routes/ara/+page.svelte); search engines may take hidden text for spam.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = join(process.argv[2] ?? 'build', 'sayi');
const COPY = /<div hidden(?:="")? data-pagefind-weight="0\.1">⸻[^<]*<\/div>/;
let count = 0;
for (const entry of readdirSync(root, { recursive: true, withFileTypes: true })) {
	if (!entry.isFile() || !entry.name.endsWith('.html')) continue;
	const path = join(entry.parentPath, entry.name);
	const html = readFileSync(path, 'utf8');
	const page = html.replace(COPY, '');
	if (page !== html) {
		writeFileSync(path, page);
		count++;
	}
	if (page.includes('⸻ ')) throw new Error(`${path}: the search copy is still there`);
}
if (!count) throw new Error('no search copies found: has the markup changed?');
console.log(`dropped the search copy from ${count} pages`);
