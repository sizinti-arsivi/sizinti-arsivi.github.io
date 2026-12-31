// Page data for issue and article pages, shared by every design. Plain serializable objects.
import type { Article, Cover, CoverImage, Image, Issue } from '#lib/types.js';
import { SECTIONS, audioUrl, bylineNote, formatPages, formatSize, formatTitle, imageUrl, pdfUrl, shorten } from '#lib/format.js';
import { allArticles, authors, categories, getArticle, getIssue, issueArticles, issueNumbers, volumes } from './content';
import { renderAphorisms, renderArticle } from './markdown';

export interface IssueInfo {
	number: number;
	volume: number;
	year: number;
	month: number;
	label: string;
}

export interface Byline {
	author: string; // display name, or "Yazarı bilinmiyor"
	authorSlug: string;
	authorTitle: string | null; // "Prof. Dr."
	note: string | null; // "Dergide “Sızıntı” imzasıyla yayımlandı"
}

export interface ContentsEntry extends Byline {
	slug: string;
	title: string;
	pages: string | null; // "s. 2–6"
	page: number | null;
	pageEnd: number | null;
	section: string | null; // display label, e.g. "Başyazı"
	category: string | null; // display name, e.g. "Tıp"
	minutes: number | null; // length of the recording, when there is one
}

export interface IssuePage {
	issue: IssueInfo;
	covers: { front: CoverImage | null; back: CoverImage | null };
	contents: ContentsEntry[];
	olcu: (Byline & { slug: string; title: string; aphorisms: string[] }) | null;
	pdf: { url: string; size: string; pages: number } | null; // the printed issue
}

export interface ArticlePage {
	issue: IssueInfo;
	article: ContentsEntry & {
		categorySlug: string | null;
		republishedIn: number[];
		firstPublishedIn: number | null;
		textMissing: boolean;
	};
	isOlcu: boolean;
	recording: { src: string; seconds: number; part: string | null } | { link: string } | null;
	opening: Image | null;
	html: string;
	aphorisms: string[] | null; // Ölçü only
	asciiText: string; // title and text without Turkish letters, indexed for searches typed in ASCII
	description: string; // for search engines: author, issue and the first words
	image: string | null; // for link previews: the opening picture, or the issue's cover
	prev: { slug: string; title: string } | null;
	next: { slug: string; title: string } | null;
}

const ASCII: Record<string, string> = { ç: 'c', ğ: 'g', ı: 'i', İ: 'I', ö: 'o', ş: 's', ü: 'u', Ç: 'C', Ğ: 'G', Ö: 'O', Ş: 'S', Ü: 'U', â: 'a', î: 'i', û: 'u', Â: 'A', Î: 'I', Û: 'U' };

/** "Işık, böbreğiyim" → "Isik, bobregiyim": the same words in plain ASCII. */
function asciify(text: string): string {
	return text.replace(/[çğıİöşüÇĞÖŞÜâîûÂÎÛ]/g, (c) => ASCII[c]);
}

function plainText(html: string): string {
	return html
		.replace(/<[^>]+>/g, ' ')
		.replace(/&quot;/g, '"')
		.replace(/&#39;|&apos;/g, "'")
		.replace(/&amp;/g, '&')
		.replace(/&lt;/g, '<')
		.replace(/&gt;/g, '>')
		.replace(/\s+/g, ' ')
		.trim();
}

function info(issue: Issue): IssueInfo {
	const { number, volume, year, month, label } = issue;
	return { number, volume, year, month, label };
}

const COVER_NOTES = {
	thumbnail: 'küçük görsel',
	mockup: 'dergi fotoğrafı',
	straightened: 'düzeltilmiş dergi fotoğrafı',
	'no-text': 'yazısı eksik görsel',
	'no-logo': 'logosu ve barkodu eksik'
};

function cover(issue: number, c: Cover | null): CoverImage | null {
	if (!c) return null;
	return {
		full: { src: imageUrl(issue, c.src), width: c.width, height: c.height },
		thumb: imageUrl(issue, c.thumb),
		note: c.note ? COVER_NOTES[c.note] : null
	};
}

function byline(a: Article): Byline {
	return {
		author: authors[a.author]?.name ?? 'Yazarı bilinmiyor',
		authorSlug: a.author,
		authorTitle: formatTitle(a.author_title),
		note: bylineNote(a.byline)
	};
}

/** "KALBİN ZÜMRÜT TEPELERİNDE" → "Kalbin Zümrüt Tepelerinde"; other names as they are. */
function displayName(name: string): string {
	if (name.length <= 3 || name !== name.toLocaleUpperCase('tr')) return name;
	return name
		.toLocaleLowerCase('tr')
		.replace(/(^|\s)(\p{L})/gu, (_, space: string, letter: string) => space + letter.toLocaleUpperCase('tr'));
}

function entry(a: Article): ContentsEntry {
	const section = a.section ? (SECTIONS[a.section] ?? a.section) : null;
	const categoryName = a.category ? displayName(categories[a.category]?.name ?? a.category) : null;
	const sameAsSection = section && categoryName?.toLocaleLowerCase('tr') === section.toLocaleLowerCase('tr');
	return {
		...byline(a),
		slug: a.slug,
		title: a.title,
		pages: formatPages(a.page, a.page_end),
		page: a.page,
		pageEnd: a.page_end,
		section,
		category: sameAsSection ? null : categoryName,
		minutes: a.audio ? Math.max(1, Math.round(a.audio.seconds / 60)) : null
	};
}

function recording(a: Article): ArticlePage['recording'] {
	if (!a.audio) return null;
	return 'link' in a.audio
		? { link: a.audio.link }
		: { src: audioUrl(a.audio.file), seconds: a.audio.seconds, part: a.audio.part ?? null };
}

export function issuePage(number: number): IssuePage | undefined {
	const issue = getIssue(number);
	if (!issue) return undefined;
	const olcu = issue.olcu ? getArticle(number, issue.olcu) : undefined;
	return {
		issue: info(issue),
		covers: { front: cover(number, issue.covers.front), back: cover(number, issue.covers.back) },
		contents: issueArticles(issue).map(entry),
		olcu: olcu
			? { ...byline(olcu), slug: olcu.slug, title: olcu.title, aphorisms: renderAphorisms(number, olcu.body) }
			: null,
		pdf: issue.pdf
			? { url: pdfUrl(issue.pdf.file), size: formatSize(issue.pdf.bytes), pages: issue.pdf.pages }
			: null
	};
}

export function articlePage(number: number, slug: string): ArticlePage | undefined {
	const issue = getIssue(number);
	const a = getArticle(number, slug);
	if (!issue || !a) return undefined;
	const isOlcu = issue.olcu === slug;
	const order = issue.articles;
	const i = order.indexOf(slug);
	const link = (s: string | undefined) => {
		const t = s ? getArticle(number, s) : undefined;
		return t ? { slug: t.slug, title: t.title } : null;
	};
	const { opening, html } = renderArticle(number, a.body);
	const text = plainText(html);
	const by = authors[a.author] ? `${authors[a.author].name}, ` : '';
	return {
		issue: info(issue),
		article: {
			...entry(a),
			categorySlug: a.category,
			republishedIn: a.republished_in,
			firstPublishedIn: a.first_published_in,
			textMissing: Boolean(a.text_missing)
		},
		isOlcu,
		recording: recording(a),
		opening,
		html,
		aphorisms: isOlcu ? renderAphorisms(number, a.body) : null,
		asciiText: asciify(`${a.title} ${text}`),
		description: shorten(`${by}Sızıntı ${issue.label} (sayı ${number}). ${a.text_missing ? '' : text}`.trim(), 160),
		image: opening?.src ?? cover(number, issue.covers.front)?.full.src ?? null,
		prev: i > 0 ? link(order[i - 1]) : null,
		next: i >= 0 && i < order.length - 1 ? link(order[i + 1]) : null
	};
}

export function issueEntries() {
	return issueNumbers().map((n) => ({ no: String(n) }));
}

export function articleEntries() {
	return issueNumbers().flatMap((n) => {
		const issue = getIssue(n)!;
		return [...issue.articles, ...(issue.olcu ? [issue.olcu] : [])].map((slug) => ({ no: String(n), slug }));
	});
}

export interface ArchiveStatus {
	imported: number;
	total: number;
	first: string | null; // label of the first imported issue
	last: string | null;
}

/** How much of the archive is on the site, for the home page note. */
export function archiveStatus(): ArchiveStatus {
	const numbers = issueNumbers();
	return {
		imported: numbers.length,
		total: volumes.reduce((sum, v) => sum + v.issues.length, 0),
		first: numbers.length ? getIssue(numbers[0])!.label : null,
		last: numbers.length ? getIssue(numbers[numbers.length - 1])!.label : null
	};
}

// --- Browsing: volumes, authors, categories ---------------------------------------------------

export interface ArticleLink extends ContentsEntry {
	issue: number;
	issueLabel: string;
	categorySlug: string | null;
}

function articleLink(a: Article): ArticleLink {
	return { ...entry(a), issue: a.issue, issueLabel: getIssue(a.issue)?.label ?? '', categorySlug: a.category };
}

const trCompare = (a: string, b: string) => a.localeCompare(b, 'tr');

function thumb(n: number): { src: string; width: number; height: number } | null {
	const c = getIssue(n)?.covers.front;
	return c ? { src: imageUrl(n, c.thumb), width: 400, height: Math.round((400 * c.height) / c.width) } : null;
}

/** "Şubat 1999" … "Ocak 2000" → "1999–2000". */
function volumeYears(labels: string[]): string {
	const years = [...new Set(labels.map((l) => l.split(' ').pop()!))];
	return years.length > 1 ? `${years[0]}–${years[years.length - 1]}` : years[0];
}

export interface VolumeCard {
	volume: number;
	years: string;
	imported: number; // how many of its issues have content
	total: number; // issues in the volume (12; the last has 5)
	cover: { src: string; width: number; height: number } | null;
}

export function volumeCards(): VolumeCard[] {
	return volumes.map((v) => {
		const imported = v.issues.filter((i) => i.imported);
		return {
			volume: v.volume,
			years: volumeYears(v.issues.map((i) => i.label)),
			imported: imported.length,
			total: v.issues.length,
			cover: imported.length ? thumb(imported[0].number) : null
		};
	});
}

export interface VolumePage {
	volume: number;
	years: string;
	issues: { number: number; label: string; imported: boolean; cover: { src: string; width: number; height: number } | null }[];
}

export function volumePage(volume: number): VolumePage | undefined {
	const v = volumes.find((x) => x.volume === volume);
	if (!v || !v.issues.some((i) => i.imported)) return undefined;
	return {
		volume: v.volume,
		years: volumeYears(v.issues.map((i) => i.label)),
		issues: v.issues.map((i) => ({ ...i, cover: i.imported ? thumb(i.number) : null }))
	};
}

/** Only volumes with content get a page. */
export function volumeEntries() {
	return volumes.filter((v) => v.issues.some((i) => i.imported)).map((v) => ({ no: String(v.volume) }));
}

export interface Summary {
	slug: string;
	name: string;
	count: number;
}

export function authorIndex(): Summary[] {
	const counts = new Map<string, number>();
	for (const a of allArticles()) counts.set(a.author, (counts.get(a.author) ?? 0) + 1);
	return [...counts]
		.map(([slug, count]) => ({ slug, name: authors[slug]?.name ?? 'Yazarı bilinmiyor', count }))
		.sort((a, b) => (a.slug === 'bilinmiyor' ? 1 : b.slug === 'bilinmiyor' ? -1 : trCompare(a.name, b.name)));
}

export function authorPage(slug: string): { slug: string; name: string; articles: ArticleLink[] } | undefined {
	const list = allArticles().filter((a) => a.author === slug);
	if (!list.length) return undefined;
	return { slug, name: authors[slug]?.name ?? 'Yazarı bilinmiyor', articles: list.map(articleLink) };
}

export function authorEntries() {
	return authorIndex().map((a) => ({ slug: a.slug }));
}

export function categoryIndex(): Summary[] {
	const counts = new Map<string, number>();
	for (const a of allArticles()) if (a.category) counts.set(a.category, (counts.get(a.category) ?? 0) + 1);
	return [...counts]
		.map(([slug, count]) => ({ slug, name: displayName(categories[slug]?.name ?? slug), count }))
		.sort((a, b) => trCompare(a.name, b.name));
}

export function categoryPage(slug: string): { slug: string; name: string; articles: ArticleLink[] } | undefined {
	const list = allArticles().filter((a) => a.category === slug);
	if (!list.length) return undefined;
	return { slug, name: displayName(categories[slug]?.name ?? slug), articles: list.map(articleLink) };
}

export function categoryEntries() {
	return categoryIndex().map((c) => ({ slug: c.slug }));
}

export interface ListenPage {
	count: number; // articles that can be listened to
	hours: number; // a recording shared by several printings counts once
	issues: { number: number; label: string; articles: ContentsEntry[] }[];
}

/** Every article with a recording, issue by issue. */
export function listenPage(): ListenPage {
	const seconds = new Map<string, number>();
	const issues: ListenPage['issues'] = [];
	let count = 0;
	for (const a of allArticles()) {
		if (!a.audio) continue;
		count++;
		seconds.set('link' in a.audio ? a.audio.link : a.audio.file, a.audio.seconds);
		if (issues.at(-1)?.number !== a.issue) {
			issues.push({ number: a.issue, label: getIssue(a.issue)!.label, articles: [] });
		}
		issues.at(-1)!.articles.push(entry(a));
	}
	const total = [...seconds.values()].reduce((sum, s) => sum + s, 0);
	return { count, hours: Math.round(total / 3600), issues };
}
