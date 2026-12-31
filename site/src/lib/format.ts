// Small display helpers shared by both server and components.

/** "s. 2–6", or "s. 42" for one page or an unknown end. */
export function formatPages(start: number | null, end: number | null): string | null {
	if (!start) return null;
	return end && end > start ? `s. ${start}–${end}` : `s. ${start}`;
}

/** Content images are served from /img/<issue>/ (static/img links to ../content/images). */
export function imageUrl(issue: number, name: string): string {
	return `/img/${issue}/${name}`;
}

/** PDFs of printed issues are assets of this GitHub release: too big for the site, and easy to take down. */
const PDF_RELEASE = 'https://github.com/sizinti-arsivi/sizinti-arsivi.github.io/releases/download/pdf/';

export function pdfUrl(file: string): string {
	return PDF_RELEASE + file;
}

/** Recordings are not in this repository: the organization's `ses-1` serves them at /ses-1/, `ses-2` at /ses-2/… */
export function audioUrl(file: string): string {
	return `/${file}`;
}

/** 8113093 → "8,1 MB". */
export function formatSize(bytes: number): string {
	return `${(bytes / 1e6).toLocaleString('tr', { minimumFractionDigits: 1, maximumFractionDigits: 1 })} MB`;
}

/** "Prof.Dr." → "Prof. Dr." for display; the data keeps what the source wrote. */
export function formatTitle(title: string | null): string | null {
	return title ? title.replace(/\.(?=\S)/g, '. ').replace(/\s+/g, ' ').trim() : null;
}

export const SECTIONS: Record<string, string> = {
	basyazi: 'Başyazı',
	olcu: 'Ölçü',
	'kalbin-zumrut-tepeleri': 'Kalbin Zümrüt Tepelerinde'
};

/** What the byline note says when the printed byline differs from the author. */
export function bylineNote(byline: string | null): string | null {
	if (!byline) return null;
	return byline === '* * *'
		? 'Dergide imzasız yayımlandı'
		: `Dergide “${byline}” imzasıyla yayımlandı`;
}

const AYLAR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];

/** Issue number → "Ocak 2000". Volumes run February → January; issue 1 = Şubat 1979. */
export function issueLabel(number: number): string {
	const volume = Math.floor((number - 1) / 12);
	const month = (((number - 1) % 12) + 1) % 12 + 1;
	const year = 1979 + volume + (month === 1 ? 1 : 0);
	return `${AYLAR[month - 1]} ${year}`;
}

/** Where the site is published: search engines and link previews need full addresses. */
export const SITE_URL = 'https://sizinti-arsivi.github.io';

/** The first words of a text, up to `max` characters. */
export function shorten(text: string, max: number): string {
	if (text.length <= max) return text;
	const cut = text.slice(0, max);
	return `${cut.slice(0, cut.lastIndexOf(' ')).replace(/[\s,;:.–-]+$/, '')}…`;
}

/** A schema.org description as the script tag search engines read. */
export function jsonLd(data: Record<string, unknown>): string {
	const json = JSON.stringify({ '@context': 'https://schema.org', ...data }).replace(/</g, '\\u003c');
	return `<script type="application/ld+json">${json}</` + 'script>';
}
