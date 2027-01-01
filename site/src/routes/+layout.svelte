<script lang="ts">
	import '../app.css';
	import '@fontsource-variable/fraunces';
	import '@fontsource-variable/fraunces/standard-italic.css';
	import '@fontsource-variable/source-serif-4';
	import '@fontsource-variable/source-serif-4/standard-italic.css';
	import favicon from '#lib/assets/favicon.svg';
	import logo from '#lib/assets/logo.svg';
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
		{ href: href('/dinle'), label: 'Dinle', match: (p: string) => p.startsWith('/dinle') },
		{ href: href('/ara'), label: 'Ara', match: (p: string) => p.startsWith('/ara') }
	];
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<header class="masthead">
	<div class="brand">
		<a class="wordmark" href={href('/')}><img src={logo} alt="Sızıntı" width="132" height="56" /></a>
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
	<p>
		Yazıların hakları yazarlarına ve hak sahiplerine aittir. Bu, kâr amacı gütmeyen gönüllü bir arşivdir.
	</p>
	<p>Soru, öneri ve katkılarınız için: <a href="mailto:sizinti-arsivi@proton.me">sizinti-arsivi@proton.me</a></p>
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
		align-items: flex-end;
		gap: 1.1rem 1rem;
		flex-wrap: wrap;
	}
	/* the masthead logo (tools/logo/); the drip hangs below the red box, about a fifth of its height */
	.wordmark {
		display: block;
		line-height: 0;
	}
	.wordmark img {
		display: block;
		height: 3.5rem;
		width: auto;
	}
	.tagline {
		padding-bottom: 0.9rem; /* level with the bottom of the red box, not the drip */
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.08em;
		color: var(--muted);
		font-size: 1rem;
	}
	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem 1.5rem;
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
	/* five items on one line of a phone */
	@media (max-width: 30rem) {
		nav {
			column-gap: 0.9rem;
			letter-spacing: 0.04em;
			font-size: 1rem;
		}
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
	.colophon a {
		color: inherit;
	}
	.colophon a:hover {
		color: var(--red);
	}
	.colophon strong {
		color: var(--ink);
		font-family: var(--display);
	}
</style>
