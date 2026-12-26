// Delete the __data.json files SvelteKit writes next to every prerendered page.
// They only feed client-side navigation, which this site doesn't use: reading pages ship no
// JavaScript (csr = false) and app.html sets data-sveltekit-reload, so every link is a full page load.
// Saves ~75 MB at 300 issues.
import { readdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';

const root = process.argv[2] ?? 'build';
let count = 0;
for (const entry of readdirSync(root, { recursive: true, withFileTypes: true })) {
	if (entry.isFile() && entry.name === '__data.json') {
		rmSync(join(entry.parentPath, entry.name));
		count++;
	}
}
console.log(`dropped ${count} __data.json files`);
