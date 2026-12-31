import { SITE_URL } from '#lib/format.js';
import { articleEntries, authorEntries, categoryEntries, issueEntries, volumeEntries } from '#lib/server/pages.js';

export const prerender = true;

/** Every page worth finding in a search engine; not the search page. */
export function GET() {
	const paths = [
		'/',
		'/yazar/',
		'/konu/',
		'/dinle/',
		...volumeEntries().map((v) => `/cilt/${v.no}/`),
		...issueEntries().map((i) => `/sayi/${i.no}/`),
		...articleEntries().map((a) => `/sayi/${a.no}/${a.slug}/`),
		...authorEntries().map((a) => `/yazar/${a.slug}/`),
		...categoryEntries().map((c) => `/konu/${c.slug}/`)
	];
	const urls = paths.map((p) => `<url><loc>${SITE_URL}${encodeURI(p)}</loc></url>`).join('\n');
	const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`;
	return new Response(xml, { headers: { 'content-type': 'application/xml' } });
}
