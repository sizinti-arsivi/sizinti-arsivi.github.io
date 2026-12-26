<script lang="ts">
	import { href } from '#lib/href.js';
	import type { ArticleLink } from '#lib/server/pages.js';

	interface Props {
		articles: ArticleLink[];
		show: 'author' | 'category'; // what the meta line adds besides issue and pages
	}

	let { articles, show }: Props = $props();

	const extra = (a: ArticleLink) =>
		[a.pages, show === 'author' ? a.author : (a.section ?? a.category)].filter(Boolean).join(' · ');
</script>

<ol class="article-list">
	{#each articles as a (`${a.issue}/${a.slug}`)}
		<li>
			<a class="title" href={href('/sayi/[no]/[slug]', { no: String(a.issue), slug: a.slug })}>{a.title}</a>
			<span class="meta">
				<a href={href('/sayi/[no]', { no: String(a.issue) })}>{a.issueLabel} · Sayı {a.issue}</a>
				{#if extra(a)}· {extra(a)}{/if}
			</span>
		</li>
	{/each}
</ol>

<style>
	.article-list {
		list-style: none;
		margin: 0;
		padding: 0;
		border-top: 2px solid var(--ink);
	}
	li {
		display: flex;
		flex-direction: column;
		padding: 0.75rem 0;
		border-bottom: 1px solid var(--rule);
	}
	.title {
		font-family: var(--display);
		font-weight: 600;
		font-size: 1.15rem;
		line-height: 1.3;
		color: inherit;
		text-decoration: none;
	}
	.title:hover {
		color: var(--red);
	}
	.meta {
		font-size: 0.95rem;
		color: var(--muted);
	}
	.meta a {
		color: inherit;
	}
	.meta a:hover {
		color: var(--red);
	}
</style>
