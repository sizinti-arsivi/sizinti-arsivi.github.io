// Shapes of the files in ../content (written by the pipeline; see specs/TECH-SPEC.md).

export interface Cover {
	src: string;
	thumb: string;
	width: number;
	height: number;
	note?: 'thumbnail' | 'mockup' | 'straightened' | 'no-text' | 'no-logo'; // a weak image (2004–2016) until a better scan is found
}

export interface Issue {
	number: number;
	volume: number;
	year: number;
	month: number;
	label: string; // "Ocak 2000"
	covers: { front: Cover | null; back: Cover | null };
	articles: string[]; // slugs in printed page order, without the Ölçü
	olcu: string | null;
	pdf?: { file: string; bytes: number; pages: number }; // the printed issue, when we have it
	printed?: { olcu: boolean | null; missing: { page: number; title: string }[] }; // read in print; for the to-recover list only
	sources: { cd: string | null; epub: string | null };
}

export interface ArticleMeta {
	id: number;
	source: string;
	title: string;
	slug: string;
	issue: number;
	volume: number;
	year: number;
	month: number;
	page: number | null;
	page_end: number | null;
	section: string | null;
	category: string | null;
	author: string; // slug; "bilinmiyor" when unknown
	author_title: string | null;
	byline: string | null;
	images: string[];
	glosses: Record<string, string>;
	first_published_in: number | null;
	republished_in: number[];
	// a reading: our own file (served at /ses-1/, /ses-2/…) or a page on another site, e.g. SoundCloud
	audio: ({ seconds: number; part?: string } & ({ file: string; bytes: number } | { link: string })) | null;
	text_missing: string | null; // why the text is missing (the sources hold another article's text)
	to_check: string[]; // what to compare with the printed issue (content/reports/to-recover.md)
	sources: Record<string, string>;
}

export interface Article extends ArticleMeta {
	body: string; // Markdown
}

export interface Author {
	name: string;
}

export interface Category {
	name: string;
	parent: string | null;
}

export interface Image {
	src: string;
	width: number;
	height: number;
}

/** A cover as the pages use it: full-size image plus a 400 px thumbnail URL. */
export interface CoverImage {
	full: Image;
	thumb: string;
	note: string | null; // shown under the cover, e.g. "küçük görsel"
}

export interface Volume {
	volume: number;
	issues: { number: number; label: string; imported: boolean }[];
}
