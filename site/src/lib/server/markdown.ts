// Article Markdown → HTML, with the syntax the pipeline writes (see specs/TECH-SPEC.md):
// CommonMark + raw HTML + {.class width=… height=…} on images + "::: center" blocks.
import MarkdownIt from 'markdown-it';
import attrs from 'markdown-it-attrs';
import container from 'markdown-it-container';
import type { Image } from '#lib/types.js';
import { imageUrl } from '#lib/format.js';

/**
 * Every unescaped "*" in our content is an italic or bold mark: the pipeline escapes the asterisks of
 * the text itself. CommonMark doesn't know that, and leaves some marks in the text: *“Pencik”*in
 * (a quote before the mark, a letter after it) or *one**two* (two italics side by side).
 */
function emphasis(md: InstanceType<typeof MarkdownIt>) {
	md.inline.State = class extends md.inline.State {
		scanDelims(start: number, canSplitWord: boolean) {
			const scanned = super.scanDelims(start, canSplitWord);
			if (this.src[start] !== '*') return scanned;
			const before = this.src[start - 1] ?? ' ';
			const after = this.src[start + scanned.length] ?? ' ';
			return { ...scanned, can_open: /\S/.test(after), can_close: /\S/.test(before) };
		}
	};
	// Marks still without a partner sit between two spans of the same kind, which are now one: drop them.
	md.inline.ruler2.after('emphasis', 'leftover_marks', (state) => {
		for (const list of [state.delimiters, ...state.tokens_meta.map((m) => m?.delimiters ?? [])]) {
			for (const d of list) {
				const token = state.tokens[d.token];
				if ((d.open || d.close) && token.type === 'text' && token.content === '*') token.content = '';
			}
		}
		return false;
	});
}

function renderer(issue: number) {
	const md = new MarkdownIt('commonmark', { html: true }).use(attrs).use(container, 'center').use(emphasis);
	// The first paragraph with real text gets class "lead" (drop cap). Short bold lines such as a
	// repeated title ("**SAMT**") and image-only paragraphs are skipped.
	md.core.ruler.push('lead_paragraph', (state) => {
		const t = state.tokens;
		for (let i = 0; i < t.length - 1; i++) {
			if (t[i].type !== 'paragraph_open' || t[i + 1].type !== 'inline') continue;
			const text = (t[i + 1].children ?? [])
				.filter((c) => c.type === 'text')
				.map((c) => c.content)
				.join('');
			if (text.trim().length >= 80 && !t[i + 1].content.startsWith('**')) {
				t[i].attrJoin('class', 'lead');
				break;
			}
		}
	});
	const image = md.renderer.rules.image!;
	md.renderer.rules.image = (tokens, idx, options, env, self) => {
		const token = tokens[idx];
		token.attrSet('src', imageUrl(issue, String(token.attrGet('src') ?? '')));
		token.attrSet('loading', 'lazy');
		token.attrSet('decoding', 'async');
		return image(tokens, idx, options, env, self);
	};
	return md;
}

const OPENING = /^!\[\]\(([^)\s]+)\)\{\.opening width=(\d+) height=(\d+)\}\n+/;

export interface RenderedArticle {
	opening: Image | null; // the printed opening banner, taken out of the body
	html: string;
}

export function renderArticle(issue: number, markdown: string): RenderedArticle {
	const m = markdown.match(OPENING);
	const rest = m ? markdown.slice(m[0].length) : markdown;
	// An article that is only an image (e.g. a poem printed as a picture) keeps it as its body.
	if (!m || !rest.trim()) return { opening: null, html: renderer(issue).render(markdown) };
	return { opening: { src: imageUrl(issue, m[1]), width: +m[2], height: +m[3] }, html: renderer(issue).render(rest) };
}

/** Ölçü: one rendered block per aphorism (they are separated by "* * *"). */
export function renderAphorisms(issue: number, markdown: string): string[] {
	const md = renderer(issue);
	return markdown
		.split(/\n\* \* \*\n/)
		.map((part) => part.trim())
		.filter(Boolean)
		.map((part) => md.render(part));
}
