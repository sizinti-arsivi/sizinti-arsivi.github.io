<script lang="ts">
	import { href } from '#lib/href.js';
	import ArticleList from '#lib/components/ArticleList.svelte';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';
	import { shorten } from '#lib/format.js';

	let { data }: PageProps = $props();
	const unknown = $derived(data.slug === 'bilinmiyor');
</script>

<Seo
	title={unknown ? 'Yazarı bilinmeyen yazılar · Sızıntı Arşivi' : `${data.name} yazıları · Sızıntı Arşivi`}
	description={shorten(
		`${unknown ? 'Sızıntı dergisinin yazarı bilinmeyen yazıları' : `${data.name}, Sızıntı dergisindeki yazıları`} (${data.articles.length}): ${data.articles.map((a) => a.title).join(', ')}`,
		160
	)}
/>

<main class="page-wrap page-narrow">
	<p class="page-kicker"><a href={href('/yazar')}>Yazarlar</a></p>
	<h1 class="page-title">{data.name}</h1>
	<p class="page-lede">
		{data.articles.length} yazı{#if unknown}. Kaynak verilerde yazarı bulunamayan yazılar; zamanla tamamlanacak.{/if}
	</p>
	<ArticleList articles={data.articles} show="category" />
</main>

<style>
	.page-kicker a {
		color: inherit;
		text-decoration: none;
	}
</style>
