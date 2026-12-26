<script lang="ts">
	import { href } from '#lib/href.js';
	import ArticleList from '#lib/components/ArticleList.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<svelte:head>
	<title>{data.name} · Sızıntı Arşivi</title>
</svelte:head>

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
