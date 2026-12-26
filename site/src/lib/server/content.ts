// Reads ../content at build time. Server-only: none of this reaches the browser.
import { parse } from 'yaml';
import type { Article, ArticleMeta, Author, Category, Issue, Volume } from '#lib/types.js';

const issueFiles = import.meta.glob('../../../../content/issues/*/issue.json', {
	eager: true,
	import: 'default'
}) as Record<string, Issue>;

const articleFiles = import.meta.glob('../../../../content/issues/*/*.md', {
	eager: true,
	query: '?raw',
	import: 'default'
}) as Record<string, string>;

const authorsFile = import.meta.glob('../../../../content/authors.json', {
	eager: true,
	import: 'default'
}) as Record<string, Record<string, Author>>;

const categoriesFile = import.meta.glob('../../../../content/categories.json', {
	eager: true,
	import: 'default'
}) as Record<string, Record<string, Category>>;

export const authors: Record<string, Author> = Object.values(authorsFile)[0] ?? {};
export const categories: Record<string, Category> = Object.values(categoriesFile)[0] ?? {};

const issues = new Map<number, Issue>();
for (const issue of Object.values(issueFiles)) issues.set(issue.number, issue);

const articles = new Map<string, Article>(); // key: `${issue}/${slug}`
for (const [path, raw] of Object.entries(articleFiles)) {
	const match = raw.match(/^---\n([\s\S]*?)\n---\n\n?([\s\S]*)$/);
	if (!match) throw new Error(`No front matter in ${path}`);
	const meta = parse(match[1]) as ArticleMeta;
	for (const key of ['id', 'title', 'slug', 'issue'] as const) {
		if (meta[key] === undefined || meta[key] === null) throw new Error(`${path}: missing "${key}"`);
	}
	articles.set(`${meta.issue}/${meta.slug}`, { ...meta, body: match[2] });
}

export function issueNumbers(): number[] {
	return [...issues.keys()].sort((a, b) => a - b);
}

export function getIssue(number: number): Issue | undefined {
	return issues.get(number);
}

export function getArticle(issue: number, slug: string): Article | undefined {
	return articles.get(`${issue}/${slug}`);
}

/** The issue's articles in printed page order, without the Ölçü. */
export function issueArticles(issue: Issue): Article[] {
	return issue.articles.map((slug) => {
		const a = getArticle(issue.number, slug);
		if (!a) throw new Error(`issue ${issue.number}: article "${slug}" listed but missing`);
		return a;
	});
}

const volumesFile = import.meta.glob('../../../../content/volumes.json', {
	eager: true,
	import: 'default'
}) as Record<string, Record<string, Volume>>;

/** All 38 volumes with their issues; `imported` marks the issues that have content. */
export const volumes: Volume[] = Object.values(Object.values(volumesFile)[0] ?? {}).sort(
	(a, b) => a.volume - b.volume
);

/** Every imported article, issue by issue in printed order (Ölçü last in each issue). */
export function allArticles(): Article[] {
	return issueNumbers().flatMap((n) => {
		const issue = getIssue(n)!;
		return [...issue.articles, ...(issue.olcu ? [issue.olcu] : [])].map((slug) => getArticle(n, slug)!);
	});
}
