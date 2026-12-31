<script lang="ts">
	import { href } from '#lib/href.js';
	import ArticleList from '#lib/components/ArticleList.svelte';
	import type { PageProps } from './$types';
	import Seo from '#lib/components/Seo.svelte';
	import { shorten } from '#lib/format.js';

	let { data }: PageProps = $props();
</script>

<Seo
	title="{data.name} yazıları · Sızıntı Arşivi"
	description={shorten(`Sızıntı dergisinin “${data.name}” yazıları (${data.articles.length}): ${data.articles.map((a) => a.title).join(', ')}`, 160)}
/>

<main class="page-wrap page-narrow">
	<p class="page-kicker"><a href={href('/konu')}>Konular</a></p>
	<h1 class="page-title">{data.name}</h1>
	<p class="page-lede">{data.articles.length} yazı</p>
	<ArticleList articles={data.articles} show="author" />
</main>

<style>
	.page-kicker a {
		color: inherit;
		text-decoration: none;
	}
</style>
