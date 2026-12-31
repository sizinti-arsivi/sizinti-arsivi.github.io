<script lang="ts">
	import { href } from '#lib/href.js';
	import Listen from '#lib/components/Listen.svelte';
	import { SITE_URL, issueLabel } from '#lib/format.js';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';

	let { data }: PageProps = $props();
	let { issue, article, opening, html, aphorisms, prev, next, isOlcu, recording } = $derived(data);

	const no = $derived(String(data.issue.number));
	const issueHref = $derived(href('/sayi/[no]', { no }));
	const articleHref = (slug: string) => href('/sayi/[no]/[slug]', { no, slug });
</script>

<Seo
	title="{article.title} · Sızıntı, sayı {issue.number}"
	description={data.description}
	image={data.image}
	type="article"
	data={{
		'@type': 'Article',
		headline: article.title,
		...(article.authorSlug !== 'bilinmiyor' && article.author !== 'Sızıntı'
			? { author: { '@type': 'Person', name: article.author, url: `${SITE_URL}${href('/yazar/[slug]', { slug: article.authorSlug })}` } }
			: {}),
		...(data.image ? { image: `${SITE_URL}${data.image}` } : {}),
		datePublished: `${issue.year}-${String(issue.month).padStart(2, '0')}`,
		inLanguage: 'tr',
		isPartOf: { '@type': 'PublicationIssue', issueNumber: issue.number, isPartOf: { '@type': 'Periodical', name: 'Sızıntı' } }
	}}
/>

<!-- Pagefind indexes this page body only; data-pagefind-* attributes give search results their metadata and filters. -->
<main class="article" data-pagefind-body>
	<nav class="crumbs" aria-label="Sayı" data-pagefind-ignore>
		<a href={issueHref}>Sayı {issue.number} · {issue.label}</a>
	</nav>

	{#if opening}
		<figure class="opening" data-pagefind-ignore>
			<img src={opening.src} width={opening.width} height={opening.height} alt="Dergideki açılış: {article.title}" />
		</figure>
	{/if}

	<header>
		{#if article.section}
			<p class="kicker">{article.section}</p>
		{:else if article.category && article.categorySlug}
			<p class="kicker"><a href={href('/konu/[slug]', { slug: article.categorySlug })}>{article.category}</a></p>
		{/if}
		<h1 data-pagefind-meta="title">{article.title}</h1>
		<span hidden data-pagefind-meta="issue:{issue.label} · Sayı {issue.number}"></span>
		<span hidden data-pagefind-meta="author:{article.author}"></span>
		{#if article.pages}<span hidden data-pagefind-meta="pages:{article.pages}"></span>{/if}
		<span hidden data-pagefind-filter="yil:{issue.year}"></span>
		<span hidden data-pagefind-filter="yazar:{article.author}"></span>
		{#if article.category}<span hidden data-pagefind-filter="kategori:{article.category}"></span>{/if}
		{#if article.section}<span hidden data-pagefind-filter="bolum:{article.section}"></span>{/if}
		<span hidden data-pagefind-sort="sayi:{issue.number}"></span>
		<p class="byline">
			{#if article.authorTitle}<span class="title">{article.authorTitle}</span>{/if}
			<a href={href('/yazar/[slug]', { slug: article.authorSlug })}>{article.author}</a>
		</p>
		{#if article.note}<p class="note" data-pagefind-ignore>{article.note}</p>{/if}
		<p class="meta" data-pagefind-ignore>
			{#if article.pages}<span>{article.pages}</span>{/if}
			{#if article.section && article.category && article.categorySlug}
				<a href={href('/konu/[slug]', { slug: article.categorySlug })}>{article.category}</a>
			{/if}
		</p>
	</header>

	{#if recording}
		<div class="listen-wrap" data-pagefind-ignore>
			<Listen {recording} title={article.title} issue={issue.number} minutes={article.minutes} />
		</div>
	{/if}

	{#if isOlcu && aphorisms}
		<div class="aphorisms">
			{#each aphorisms as aphorism, i (i)}
				<!-- trusted: rendered at build time from our own content files -->
				<div class="aphorism">{@html aphorism}</div>
			{/each}
		</div>
	{:else if article.textMissing}
		<p class="missing">Bu yazının metni kaynaklarımızda eksik. Basılı nüshadan tamamlanacak.</p>
	{:else}
		<!-- trusted: rendered at build time from our own content files -->
		<div class="body">{@html html}</div>
	{/if}

	<!-- The same text without Turkish letters, so searches typed in ASCII ("isik") find "ışık". Not shown.
	     "⸻" marks where the copy starts: the search page maps a match in the copy back to the original
	     text to show a Turkish snippet (src/routes/ara/+page.svelte).
	     The build removes it once the search index is made (scripts/drop-search-copy.mjs). -->
	<div hidden data-pagefind-weight="0.1">⸻ {data.asciiText}</div>

	{#if article.republishedIn.length || article.firstPublishedIn}
		<p class="reprint">
			{#if article.firstPublishedIn}
				Bu yazı ilk olarak {issueLabel(article.firstPublishedIn)} ({article.firstPublishedIn}. sayı) yayımlandı.
			{/if}
			{#if article.republishedIn.length}
				Bu yazı {article.republishedIn.map((n) => `${issueLabel(n)} (${n}. sayı)`).join(' ve ')} sayısında yeniden yayımlandı.
			{/if}
		</p>
	{/if}

	<nav class="pager" aria-label="Sayıdaki diğer yazılar" data-pagefind-ignore>
		{#if !prev && !next}
			<a class="prev" href={issueHref}><small>Sayıya dön</small>{issue.label} · İçindekiler</a>
		{/if}
		{#if prev}
			<a class="prev" href={articleHref(prev.slug)}><small>Önceki yazı</small>{prev.title}</a>
		{/if}
		{#if next}
			<a class="next" href={articleHref(next.slug)}><small>Sonraki yazı</small>{next.title}</a>
		{/if}
	</nav>
</main>

<style>
	.article {
		max-width: 44rem;
		margin: 0 auto;
		padding: 1.25rem 1rem 0;
	}
	.crumbs a {
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.1em;
		color: var(--red);
		text-decoration: none;
	}
	.opening {
		margin: 1.25rem 0 0;
	}
	.opening img {
		display: block;
		width: 100%;
		height: auto;
	}
	/* Scans have white backgrounds: in light mode let them sit on the paper tone. */
	.opening img,
	.body :global(img) {
		mix-blend-mode: multiply;
	}
	@media (prefers-color-scheme: dark) {
		.opening img,
		.body :global(img) {
			mix-blend-mode: normal;
		}
	}
	header {
		margin: 1.75rem 0 2rem;
		padding-bottom: 1.25rem;
		border-bottom: 1px solid var(--rule);
	}
	.kicker {
		margin: 0;
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.1em;
		color: var(--red);
	}
	h1 {
		margin: 0.2rem 0 0.5rem;
		font-family: var(--display);
		font-weight: 650;
		font-size: clamp(2rem, 6vw, 3rem);
		line-height: 1.08;
		letter-spacing: -0.015em;
	}
	.byline {
		margin: 0;
		font-style: italic;
		font-size: 1.15rem;
	}
	.byline .title {
		font-style: normal;
		font-variant: small-caps;
		letter-spacing: 0.04em;
		margin-right: 0.25em;
		color: var(--muted);
	}
	.kicker a,
	.byline a,
	.meta a {
		color: inherit;
		text-decoration: none;
	}
	.kicker a:hover,
	.byline a:hover,
	.meta a:hover {
		color: var(--red);
		text-decoration: underline;
	}
	/* No box of its own, so the player can stay in view along the whole article. */
	.listen-wrap {
		display: contents;
	}
	.missing {
		margin: 2rem 0;
		padding: 1rem 1.25rem;
		border-left: 3px solid var(--red);
		background: var(--paper-2);
		font-style: italic;
		color: var(--muted);
	}
	.note {
		margin: 0.15rem 0 0;
		font-size: 0.9rem;
		color: var(--muted);
	}
	.meta {
		margin: 0.75rem 0 0;
		display: flex;
		gap: 1rem;
		font-size: 0.95rem;
		color: var(--muted);
		font-variant-numeric: lining-nums;
	}
	.body {
		font-size: 1.2rem;
		line-height: 1.62;
		hyphens: auto;
	}
	/* Justified like the print edition, but only where the column is wide enough: on phones it
	   leaves big gaps between words. */
	@media (min-width: 40rem) {
		.body {
			text-align: justify;
		}
	}
	.body :global(p) {
		margin: 0;
		text-indent: 1.5em;
	}
	.body :global(p:first-child),
	.body :global(p.lead) {
		text-indent: 0;
	}
	/* Drop cap sunk exactly two lines where supported; a float elsewhere. */
	.body :global(p.lead::first-letter) {
		font-family: var(--display);
		font-weight: 700;
		color: var(--red);
		initial-letter: 2;
		-webkit-initial-letter: 2;
		margin-right: 0.1em;
	}
	@supports not ((initial-letter: 2) or (-webkit-initial-letter: 2)) {
		.body :global(p.lead::first-letter) {
			float: left;
			font-size: 3.6em;
			line-height: 0.85;
			padding: 0.05em 0.08em 0 0;
			margin-right: 0;
		}
	}
	.body :global(img) {
		display: block;
		max-width: 100%;
		height: auto;
		margin: 1.25rem auto;
	}
	.body :global(img.inline) {
		display: inline;
		margin: 0 0.15em;
		vertical-align: middle;
		max-height: 2.2em;
		width: auto;
	}
	.body :global(img.left) {
		float: left;
		max-width: 50%;
		margin: 0.35rem 1.25rem 0.75rem 0;
	}
	.body :global(img.right) {
		float: right;
		max-width: 50%;
		margin: 0.35rem 0 0.75rem 1.25rem;
	}
	.body :global(img.wide) {
		width: 100%;
	}
	.body :global(p:has(> img:only-child)) {
		text-indent: 0;
	}
	.body :global(hr) {
		border: 0;
		margin: 1.25rem 0;
		text-align: center;
	}
	.body :global(hr)::after {
		content: '✻ ✻ ✻';
		color: var(--red);
		letter-spacing: 0.4em;
		font-size: 0.8rem;
	}
	.body :global(.center) {
		text-align: center;
	}
	.aphorisms .aphorism {
		font-size: 1.25rem;
		font-style: italic;
		line-height: 1.6;
	}
	.aphorisms .aphorism :global(p) {
		margin: 0;
	}
	.aphorisms .aphorism + .aphorism::before {
		content: '✻';
		display: block;
		text-align: center;
		color: var(--red);
		font-style: normal;
		margin: 1rem 0;
	}
	.reprint {
		margin: 2rem 0 0;
		font-size: 0.95rem;
		font-style: italic;
		color: var(--muted);
	}
	.pager {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 1rem;
		margin-top: 3rem;
		border-top: 2px solid var(--ink);
		padding-top: 1rem;
	}
	.pager a {
		display: flex;
		flex-direction: column;
		color: inherit;
		text-decoration: none;
		font-family: var(--display);
		font-weight: 600;
		line-height: 1.3;
	}
	.pager small {
		font-variant: small-caps;
		letter-spacing: 0.1em;
		color: var(--red);
		font-weight: 500;
	}
	.pager .next {
		grid-column: 2;
		text-align: right;
	}
</style>
