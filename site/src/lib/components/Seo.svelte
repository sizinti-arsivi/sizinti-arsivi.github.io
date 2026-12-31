<script lang="ts">
	// Title and tags for search engines and link previews. Every page has one.
	import { page } from '$app/state';
	import { SITE_URL, jsonLd } from '#lib/format.js';

	interface Props {
		title: string;
		description: string;
		image?: string | null; // root-absolute path
		type?: 'website' | 'article';
		data?: Record<string, unknown> | null; // schema.org description of the page
	}

	let { title, description, image = null, type = 'website', data = null }: Props = $props();
	const url = $derived(SITE_URL + page.url.pathname);
</script>

<svelte:head>
	<title>{title}</title>
	<meta name="description" content={description} />
	<link rel="canonical" href={url} />
	<meta property="og:site_name" content="Sızıntı Arşivi" />
	<meta property="og:locale" content="tr_TR" />
	<meta property="og:type" content={type} />
	<meta property="og:title" content={title} />
	<meta property="og:description" content={description} />
	<meta property="og:url" content={url} />
	{#if image}<meta property="og:image" content={SITE_URL + image} />{/if}
	<!-- trusted: JSON made at build time from our own content, with "<" escaped -->
	{#if data}{@html jsonLd(data)}{/if}
</svelte:head>
