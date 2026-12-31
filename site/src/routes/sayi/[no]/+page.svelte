<script lang="ts">
	import { href } from '#lib/href.js';
	import CoverDialog from '#lib/components/CoverDialog.svelte';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';
	import { shorten } from '#lib/format.js';

	let { data }: PageProps = $props();
	let { issue, covers, contents, olcu, pdf } = $derived(data);
	// one known page among many (392) is no reason for a column of blanks
	let hasPages = $derived(contents.filter((c) => c.pages).length > contents.length / 2);

	const articleHref = (slug: string) =>
		href('/sayi/[no]/[slug]', { no: String(data.issue.number), slug });
	const range = (pages: string | null) => (pages ? pages.replace('s. ', '') : '');
	const thumbHeight = (c: { full: { width: number; height: number } }) =>
		Math.round((400 * c.full.height) / c.full.width);
</script>

<Seo
	title="Sızıntı {issue.label}, sayı {issue.number} · Sızıntı Arşivi"
	description={shorten(`Sızıntı dergisinin ${issue.label} sayısı (cilt ${issue.volume}, sayı ${issue.number}): ${data.contents.map((c) => c.title).join(', ')}`, 160)}
	image={data.covers.front?.full.src}
	data={{
		'@type': 'PublicationIssue',
		issueNumber: issue.number,
		datePublished: `${issue.year}-${String(issue.month).padStart(2, '0')}`,
		isPartOf: { '@type': 'Periodical', name: 'Sızıntı' }
	}}
/>

<main class="issue">
	<p class="dateline">{issue.label}<span>·</span>Yıl {issue.volume}<span>·</span>Sayı {issue.number}</p>

	<div class="layout">
		<section class="covers" aria-label="Kapaklar">
			{#if !covers.front && !covers.back}
				<div class="no-covers">
					<span class="frame" aria-hidden="true">{issue.label}</span>
					<p>Bu sayının kapakları kaynaklarımızda yok; basılı nüshadan eklenecek.</p>
				</div>
			{/if}
			{#if covers.front}
				<figure class="cover">
					<CoverDialog id="kapak-on" cover={covers.front} label="Ön kapak, {issue.label}">
						<img
							src={covers.front.thumb}
							width="400"
							height={thumbHeight(covers.front)}
							alt="Ön kapak, {issue.label}"
						/>
					</CoverDialog>
					<figcaption>Ön kapak{covers.front.note ? ` · ${covers.front.note}` : ''}</figcaption>
				</figure>
			{/if}
			{#if covers.front && !covers.back}
				<div class="no-back">
					<span class="frame" aria-hidden="true">Arka kapak</span>
					<p>Arka kapak kaynaklarımızda yok.</p>
				</div>
			{/if}
			{#if covers.back}
				<figure class="cover">
					<CoverDialog id="kapak-arka" cover={covers.back} label="Arka kapak, {issue.label}">
						<img
							src={covers.back.thumb}
							width="400"
							height={thumbHeight(covers.back)}
							alt="Arka kapak, {issue.label}"
						/>
					</CoverDialog>
					<figcaption>Arka kapak{covers.back.note ? ` · ${covers.back.note}` : ''}</figcaption>
				</figure>
			{/if}
			{#if pdf}
				<a class="pdf-link" href={pdf.url} download>
					<span class="pdf-action">PDF olarak indir</span>
					<span class="pdf-size">{pdf.pages} sayfa · {pdf.size}</span>
				</a>
			{/if}
		</section>

		<section class="toc" aria-labelledby="contents-title">
			<h2 id="contents-title">İçindekiler</h2>
			{#if !hasPages}
				<p class="toc-note">Sayfa numaraları kaynaklarımızda yok; yazılar dergideki sırasıyla.</p>
			{/if}
			<ol class={{ 'no-pages': !hasPages }}>
				{#each contents as c (c.slug)}
					<li>
						<a href={articleHref(c.slug)}>
							{#if hasPages}<span class="pages" aria-label={c.pages ?? ''}>{range(c.pages)}</span>{/if}
							<span class="entry">
								{#if c.section}<span class="section">{c.section}</span>{/if}
								<span class="title">{c.title}</span>
								<span class="author">{c.authorTitle ? `${c.authorTitle} ` : ''}{c.author}</span>
								{#if c.minutes}
									<span class="has-audio">
										<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" /></svg>Dinle · {c.minutes} dk
									</span>
								{/if}
							</span>
						</a>
					</li>
				{/each}
			</ol>
		</section>

		{#if olcu}
			<aside class="olcu" aria-labelledby="olcu-title">
				<h2 id="olcu-title"><a href={articleHref(olcu.slug)}>{olcu.title}</a></h2>
				{#each olcu.aphorisms as aphorism, i (i)}
					<!-- trusted: rendered at build time from our own content files -->
					<div class="aphorism">{@html aphorism}</div>
				{/each}
				<p class="signature">{olcu.author}</p>
			</aside>
		{/if}
	</div>
</main>

<style>
	.issue {
		max-width: 72rem;
		margin: 0 auto;
		padding: 1.25rem 1rem 0;
	}
	.dateline {
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.12em;
		font-size: 1.05rem;
		color: var(--red);
		margin: 0 0 1rem;
	}
	.dateline span {
		margin: 0 0.5em;
		color: var(--muted);
	}
	/* Phone: covers, contents, Ölçü. Desktop: covers and Ölçü on the left, contents beside them. */
	.layout {
		display: grid;
		gap: 1.75rem;
		grid-template-areas: 'covers' 'toc' 'olcu';
	}
	@media (min-width: 52rem) {
		.layout {
			grid-template-columns: minmax(16rem, 2fr) 3fr;
			grid-template-areas: 'covers toc' 'olcu toc';
			grid-template-rows: auto 1fr;
			column-gap: 2.5rem;
			align-items: start;
		}
	}
	.covers {
		grid-area: covers;
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 0.85rem;
		max-width: 26rem;
	}
	.cover {
		margin: 0;
	}
	.cover img {
		display: block;
		width: 100%;
		height: auto;
		box-shadow:
			0 1px 2px rgb(0 0 0 / 0.15),
			0 6px 18px rgb(0 0 0 / 0.18);
		transition: transform 0.15s ease;
	}
	.cover:hover img,
	.cover:focus-within img {
		transform: translateY(-3px);
	}
	.cover figcaption {
		margin-top: 0.45rem;
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.08em;
		font-size: 0.85rem;
		color: var(--muted);
	}
	.pdf-link {
		grid-column: 1 / -1;
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		justify-content: center;
		gap: 0.1rem 0.75rem;
		padding: 0.6rem 1rem;
		background: var(--red);
		color: var(--red-ink);
		font-family: var(--display);
		text-decoration: none;
	}
	.pdf-link:hover .pdf-action {
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}
	.pdf-action {
		font-weight: 700;
		font-size: 1.05rem;
	}
	.pdf-size {
		font-size: 0.9rem;
		font-variant-numeric: lining-nums;
	}
	.toc {
		grid-area: toc;
	}
	.toc h2 {
		font-family: var(--display);
		font-weight: 700;
		font-size: clamp(1.9rem, 4.5vw, 2.6rem);
		letter-spacing: -0.01em;
		line-height: 1.1;
		margin: 0 0 0.75rem;
		color: var(--red);
	}
	.toc ol {
		list-style: none;
		margin: 0;
		padding: 0;
		border-top: 2px solid var(--ink);
	}
	.toc li {
		border-bottom: 1px solid var(--rule);
	}
	.toc a {
		display: grid;
		grid-template-columns: 4.25rem 1fr;
		gap: 1rem;
		align-items: start;
		padding: 0.7rem 0;
		color: inherit;
		text-decoration: none;
	}
	.no-pages a {
		grid-template-columns: 1fr;
	}
	.toc-note {
		margin: -0.25rem 0 0.75rem;
		font-size: 0.9rem;
		font-style: italic;
		color: var(--muted);
	}
	.no-covers {
		grid-column: 1 / -1;
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 0.85rem;
		align-items: center;
	}
	.no-covers .frame {
		display: grid;
		place-items: center;
		aspect-ratio: 400 / 576;
		border: 1px dashed var(--rule);
		font-family: var(--display);
		font-size: 1.1rem;
		color: var(--muted);
		text-align: center;
		padding: 0.5rem;
	}
	.no-back .frame {
		display: grid;
		place-items: center;
		aspect-ratio: 400 / 576;
		border: 1px dashed var(--rule);
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.08em;
		color: var(--muted);
	}
	.no-back p {
		margin: 0.45rem 0 0;
		font-size: 0.85rem;
		font-style: italic;
		color: var(--muted);
	}
	.no-covers p {
		margin: 0;
		font-size: 0.9rem;
		font-style: italic;
		color: var(--muted);
	}
	.pages:empty {
		background: none;
	}
	.toc a:hover .title {
		color: var(--red);
	}
	.pages {
		background: var(--red);
		color: var(--red-ink);
		font-family: var(--display);
		font-weight: 700;
		font-variant-numeric: lining-nums tabular-nums;
		text-align: center;
		padding: 0.15rem 0.25rem;
		font-size: 1rem;
		line-height: 1.5;
	}
	.entry {
		display: flex;
		flex-direction: column;
	}
	.section {
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.08em;
		font-size: 0.85rem;
		color: var(--red);
	}
	.title {
		font-family: var(--display);
		font-weight: 600;
		font-size: 1.15rem;
		line-height: 1.3;
	}
	.author {
		font-style: italic;
		color: var(--muted);
		font-size: 0.98rem;
	}
	.has-audio {
		display: flex;
		align-items: center;
		gap: 0.3rem;
		margin-top: 0.15rem;
		font-family: var(--display);
		font-size: 0.9rem;
		font-variant-numeric: lining-nums;
		color: var(--red);
	}
	.has-audio svg {
		width: 0.85rem;
		fill: currentColor;
	}
	.olcu {
		grid-area: olcu;
		border-top: 3px solid var(--red);
		background: var(--paper-2);
		padding: 1.25rem 1.4rem 1rem;
	}
	.olcu h2 {
		margin: 0 0 1rem;
		font-family: var(--display);
		font-weight: 600;
		font-size: 1.3rem;
		line-height: 1.2;
	}
	.olcu h2 a {
		color: inherit;
		text-decoration: none;
	}
	.aphorism {
		font-style: italic;
		font-size: 1rem;
		line-height: 1.55;
	}
	.aphorism :global(p) {
		margin: 0;
	}
	.aphorism + .aphorism::before {
		content: '✻';
		display: block;
		text-align: center;
		color: var(--red);
		font-style: normal;
		margin: 0.6rem 0;
		font-size: 0.85rem;
	}
	.signature {
		margin: 1rem 0 0;
		text-align: right;
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.06em;
		color: var(--muted);
		font-size: 0.95rem;
	}
</style>
