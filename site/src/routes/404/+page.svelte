<script lang="ts">
	import { href } from '#lib/href.js';
</script>

<svelte:head>
	<title>Sayfa bulunamadı · Sızıntı Arşivi</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<main class="page-wrap page-narrow">
	<p class="page-kicker">404</p>
	<h1 class="page-title">Bu sayfa bulunamadı</h1>
	<p class="page-lede">
		Aradığınız sayı ya da yazı arşivde henüz yok, ya da adres değişmiş olabilir.
	</p>
	<p><a href={href('/')}>Ciltlere dön</a></p>
</main>

<style>
	a {
		color: var(--red);
	}
</style>
