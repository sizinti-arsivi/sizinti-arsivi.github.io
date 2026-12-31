<script lang="ts">
	import { href } from '#lib/href.js';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';

	let { data }: PageProps = $props();
</script>

<Seo
	title="Sesli yazılar · Sızıntı Arşivi"
	description="Sızıntı dergisinden dinleyebileceğiniz {data.count} yazı, yaklaşık {data.hours} saat ses kaydı."
/>

<main class="page-wrap page-narrow">
	<h1 class="page-title">Dinle</h1>
	<p class="page-lede">Ses kaydı olan {data.count} yazı, yaklaşık {data.hours} saat. Dinlemek için yazıyı açın.</p>

	<ol class="issues">
		{#each data.issues as issue (issue.number)}
			<li class="issue">
				<h2>
					<a href={href('/sayi/[no]', { no: String(issue.number) })}>{issue.label} <small>Sayı {issue.number}</small></a>
				</h2>
				<ul>
					{#each issue.articles as a (a.slug)}
						<li>
							<a class="title" href={href('/sayi/[no]/[slug]', { no: String(issue.number), slug: a.slug })}>{a.title}</a>
							<span class="meta">{a.author} · {a.minutes} dk</span>
						</li>
					{/each}
				</ul>
			</li>
		{/each}
	</ol>
</main>

<style>
	.issues,
	ul {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.issues {
		border-top: 2px solid var(--ink);
	}
	.issue {
		display: grid;
		grid-template-columns: 9rem 1fr;
		gap: 0.25rem 1.5rem;
		padding: 0.75rem 0;
		border-bottom: 1px solid var(--rule);
	}
	h2 {
		margin: 0;
		font-size: 0.95rem;
		font-weight: 400;
		line-height: 1.6;
		color: var(--muted);
	}
	h2 small {
		display: block;
		font-size: inherit;
	}
	h2 a {
		color: inherit;
		text-decoration: none;
	}
	ul li + li {
		margin-top: 0.75rem;
	}
	.title {
		display: block;
		font-family: var(--display);
		font-weight: 600;
		font-size: 1.15rem;
		line-height: 1.3;
		color: inherit;
		text-decoration: none;
	}
	h2 a:hover,
	.title:hover {
		color: var(--red);
	}
	.meta {
		font-size: 0.95rem;
		color: var(--muted);
	}
	@media (max-width: 34rem) {
		.issue {
			grid-template-columns: 1fr;
		}
		h2 small {
			display: inline;
		}
		h2 small::before {
			content: '· ';
		}
	}
</style>
