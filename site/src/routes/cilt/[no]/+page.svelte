<script lang="ts">
	import { href } from '#lib/href.js';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';

	let { data }: PageProps = $props();
</script>

<Seo
	title="Sızıntı cilt {data.volume} ({data.years}) · Sızıntı Arşivi"
	description="Sızıntı dergisinin {data.volume}. cildi, {data.years}: {data.issues.length} sayının kapakları, içindekiler ve bütün yazıları."
	image={data.issues.find((i) => i.cover)?.cover?.src}
/>

<main class="page-wrap">
	<p class="page-kicker"><a href={href('/')}>Ciltler</a></p>
	<h1 class="page-title">Cilt {data.volume}</h1>
	<p class="page-lede">{data.years} · {data.issues.length} sayı</p>

	<ul class="issues">
		{#each data.issues as issue (issue.number)}
			<li>
				{#if issue.imported}
					<a class="issue" href={href('/sayi/[no]', { no: String(issue.number) })}>
						{#if issue.cover}
							<img src={issue.cover.src} width={issue.cover.width} height={issue.cover.height} alt="" />
						{:else}
							<span class="frame no-cover" aria-hidden="true">{issue.number}</span>
						{/if}
						<span class="name">{issue.label}</span>
						<span class="number">Sayı {issue.number}</span>
					</a>
				{:else}
					<div class="issue pending">
						<span class="frame" aria-hidden="true">{issue.number}</span>
						<span class="name">{issue.label}</span>
						<span class="number">Sayı {issue.number} · henüz yüklenmedi</span>
					</div>
				{/if}
			</li>
		{/each}
	</ul>
</main>

<style>
	.page-kicker a {
		color: inherit;
		text-decoration: none;
	}
	.issues {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(9rem, 1fr));
		gap: 1.5rem 1rem;
	}
	.issue {
		display: flex;
		flex-direction: column;
		color: inherit;
		text-decoration: none;
	}
	.issue img,
	.frame {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 400 / 576;
	}
	.issue img {
		box-shadow:
			0 1px 2px rgb(0 0 0 / 0.15),
			0 6px 18px rgb(0 0 0 / 0.18);
		transition: transform 0.15s ease;
	}
	a.issue:hover img {
		transform: translateY(-3px);
	}
	/* loaded, but the sources have no cover (2004–2016) */
	.frame.no-cover {
		border-style: solid;
		background: var(--paper-2);
		color: var(--muted);
	}
	.frame {
		display: grid;
		place-items: center;
		border: 1px dashed var(--rule);
		font-family: var(--display);
		font-size: 1.6rem;
		color: var(--rule);
	}
	.name {
		margin-top: 0.5rem;
		font-family: var(--display);
		font-weight: 600;
	}
	.number {
		font-size: 0.85rem;
		color: var(--muted);
	}
	.pending .name {
		color: var(--muted);
		font-weight: 500;
	}
</style>
