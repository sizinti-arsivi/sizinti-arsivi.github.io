<script lang="ts">
	import '../app.css';
	import '@fontsource-variable/fraunces';
	import '@fontsource-variable/fraunces/standard-italic.css';
	import '@fontsource-variable/source-serif-4';
	import '@fontsource-variable/source-serif-4/standard-italic.css';
	import favicon from '#lib/assets/favicon.svg';
	import { href } from '#lib/href.js';
	import { page } from '$app/state';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const nav = [
		{
			href: href('/'),
			label: 'Ciltler',
			match: (p: string) => p === '/' || p.startsWith('/cilt') || p.startsWith('/sayi')
		},
		{ href: href('/yazar'), label: 'Yazarlar', match: (p: string) => p.startsWith('/yazar') },
		{ href: href('/konu'), label: 'Konular', match: (p: string) => p.startsWith('/konu') },
		{ href: href('/ara'), label: 'Ara', match: (p: string) => p.startsWith('/ara') }
	];
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<header class="masthead">
	<div class="brand">
		<a class="wordmark" href={href('/')}>Sızıntı</a>
		<span class="tagline">Aylık İlim-Kültür Dergisi · Arşiv</span>
	</div>
	<nav aria-label="Ana menü">
		{#each nav as item (item.label)}
			<a href={item.href} aria-current={item.match(page.url.pathname) ? 'page' : undefined}>{item.label}</a>
		{/each}
	</nav>
</header>

{@render children()}

<footer class="colophon">
	<p>
		<strong>Sızıntı Arşivi</strong> · Aylık ilim-kültür dergisi Sızıntı’nın 1979–2016 yılları arasında yayımlanan
		sayıları. Yazılar dergide yayımlandığı gibidir.
	</p>
	<p>Pilot sürüm: şimdilik Ocak 2000 sayısı.</p>
</footer>

<style>
	.masthead {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 1rem 2rem;
		flex-wrap: wrap;
		max-width: 72rem;
		margin: 0 auto;
		padding: 1.25rem 1rem 1rem;
		border-bottom: 1px solid var(--rule);
	}
	.brand {
		display: flex;
		align-items: baseline;
		gap: 1.1rem 1rem;
		flex-wrap: wrap;
	}
	.wordmark {
		position: relative;
		background: var(--red);
		color: var(--red-ink);
		font-family: var(--display);
		font-style: italic;
		font-weight: 800;
		font-size: 1.9rem;
		line-height: 1;
		padding: 0.2em 0.45em 0.25em;
		text-decoration: none;
		letter-spacing: -0.01em;
	}
	/* a nod to the masthead's drip, not a copy of the logo */
	/* the drip starts on the last letter, inside the red box, and runs out below it */
	.wordmark::after {
		content: '';
		position: absolute;
		right: 0.5em;
		top: 62%;
		width: 3px;
		height: 1em;
		border-radius: 0 0 3px 3px;
		background: var(--blue);
	}
	.tagline {
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.08em;
		color: var(--muted);
		font-size: 1rem;
	}
	nav {
		display: flex;
		gap: 1.5rem;
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.08em;
		font-size: 1.05rem;
	}
	nav a {
		color: var(--ink);
		text-decoration: none;
		padding-bottom: 0.15rem;
		border-bottom: 2px solid transparent;
	}
	nav a:hover {
		color: var(--red);
	}
	nav a[aria-current='page'] {
		color: var(--red);
		border-bottom-color: var(--red);
	}
	.colophon {
		max-width: 72rem;
		margin: 4rem auto 0;
		padding: 1.5rem 1rem 3rem;
		border-top: 1px solid var(--rule);
		font-size: 0.9rem;
		color: var(--muted);
	}
	.colophon p {
		margin: 0 0 0.4rem;
		max-width: 46rem;
	}
	.colophon strong {
		color: var(--ink);
		font-family: var(--display);
	}
</style>
