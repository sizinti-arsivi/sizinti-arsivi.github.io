<script lang="ts">
	import { href } from '#lib/href.js';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';
	import { SITE_URL } from '#lib/format.js';

	let { data }: PageProps = $props();
</script>

<Seo
	title="Sızıntı Dergisi Arşivi (1979–2016): bütün sayılar ve yazılar"
	description="Sızıntı dergisinin 1979–2016 yılları arasında çıkan 449 sayısı: bütün yazılar, kapaklar ve görseller. Okuyun, arayın, dinleyin."
	image={data.volumes[0]?.cover?.src}
	data={{ '@type': 'WebSite', name: 'Sızıntı Arşivi', alternateName: 'Sızıntı Dergisi Arşivi', url: `${SITE_URL}/`, inLanguage: 'tr' }}
/>

<svelte:head>
	<!-- Google Search Console checks this line from time to time: keep it -->
	<meta name="google-site-verification" content="AdzkZOwfI7Oqw8UescE_mBK0yb55fEOVVnevTuNv8bQ" />
</svelte:head>

<main class="home">
	<section class="intro">
		<h1>Sızıntı Arşivi</h1>
		<p>
			Aylık ilim-kültür dergisi Sızıntı, 1979’dan 2016’ya kadar 38 cilt, 449 sayı yayımlandı. Bu arşiv, bütün
			sayıları yazıları, kapakları ve görselleriyle yeniden okunabilir hâle getiriyor.
		</p>
		{#if data.status.imported < data.status.total}
			<p class="status-note">
				Şimdilik {data.status.total} sayının {data.status.imported} tanesi yüklü ({data.status.first} – {data.status.last}).
				Diğer sayılar hazırlanıyor.
			</p>
		{/if}
	</section>

	<section aria-labelledby="volumes-title">
		<h2 id="volumes-title">Ciltler</h2>
		<p class="section-note">Her cilt şubat sayısıyla başlar, ocak sayısıyla biter. Kesik çizgili ciltler henüz yüklenmedi.</p>
		<ul class="volumes">
			{#each data.volumes as v (v.volume)}
				<li>
					{#if v.imported}
						<a class="volume" href={href('/cilt/[no]', { no: String(v.volume) })}>
							{#if v.cover}
								<img src={v.cover.src} width={v.cover.width} height={v.cover.height} alt="" />
							{:else}
								<span class="frame no-cover" aria-hidden="true">{v.volume}</span>
							{/if}
							<span class="name">Cilt {v.volume}</span>
							<span class="years">{v.years}{v.imported < v.total ? ` · ${v.imported}/${v.total} sayı` : ''}</span>
						</a>
					{:else}
						<div class="volume pending">
							<span class="frame" aria-hidden="true">{v.volume}</span>
							<span class="name">Cilt {v.volume}</span>
							<span class="years">{v.years}</span>
						</div>
					{/if}
				</li>
			{/each}
		</ul>
	</section>
</main>

<style>
	.home {
		max-width: 72rem;
		margin: 0 auto;
		padding: 2rem 1rem 0;
	}
	.intro {
		max-width: 40rem;
	}
	h1 {
		margin: 0 0 0.75rem;
		font-family: var(--display);
		font-weight: 700;
		font-size: clamp(2.2rem, 6vw, 3.4rem);
		line-height: 1.05;
		letter-spacing: -0.015em;
	}
	.intro p {
		margin: 0 0 0.75rem;
	}
	.status-note {
		font-style: italic;
		color: var(--muted);
	}
	h2 {
		margin: 2.5rem 0 1rem;
		font-family: var(--display);
		font-weight: 700;
		font-size: 1.8rem;
		color: var(--red);
	}
	.volumes {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: 1.5rem 1rem;
	}
	.volumes {
		grid-template-columns: repeat(auto-fill, minmax(6rem, 1fr));
		gap: 1.25rem 0.85rem;
	}
	.section-note {
		margin: -0.5rem 0 1.25rem;
		color: var(--muted);
		font-size: 0.95rem;
	}
	.volume {
		display: flex;
		flex-direction: column;
		color: inherit;
		text-decoration: none;
	}
	.volume img,
	.frame {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 400 / 576;
	}
	.volume img {
		box-shadow:
			0 1px 2px rgb(0 0 0 / 0.15),
			0 6px 18px rgb(0 0 0 / 0.18);
		transition: transform 0.15s ease;
	}
	a.volume:hover img {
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
	.years {
		font-size: 0.85rem;
		color: var(--muted);
	}
	.pending .name {
		color: var(--muted);
		font-weight: 500;
	}
</style>
