<script lang="ts">
	import { href } from '#lib/href.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<svelte:head>
	<title>Konular · Sızıntı Arşivi</title>
</svelte:head>

<main class="page-wrap">
	<h1 class="page-title">Konular</h1>
	<p class="page-lede">{data.categories.length} konu · arşive yüklenen sayılardaki yazılar</p>

	<ul class="index">
		{#each data.categories as a (a.slug)}
			<li>
				<a href={href('/konu/[slug]', { slug: a.slug })}>{a.name}</a>
				<span class="count">{a.count}</span>
			</li>
		{/each}
	</ul>
</main>

<style>
	.index {
		list-style: none;
		margin: 0;
		padding: 0;
		columns: 16rem;
		column-gap: 2.5rem;
	}
	li {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		padding: 0.4rem 0;
		border-bottom: 1px solid var(--rule);
		break-inside: avoid;
	}
	a {
		color: inherit;
		text-decoration: none;
		font-family: var(--display);
		font-weight: 500;
	}
	a:hover {
		color: var(--red);
	}
	.count {
		color: var(--muted);
		font-variant-numeric: tabular-nums;
	}
</style>
