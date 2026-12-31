<script lang="ts">
	import { onMount } from 'svelte';
	import Seo from '#lib/components/Seo.svelte';

	interface ResultData {
		url: string;
		excerpt: string;
		content: string; // the page's indexed text; `locations` are word indexes into it
		locations: number[];
		weighted_locations: { location: number; balanced_score: number }[];
		meta: { title?: string; issue?: string; author?: string; pages?: string };
	}
	interface Hit {
		id: string;
		score: number;
		data(): Promise<ResultData>;
	}
	interface Pagefind {
		options(o: Record<string, unknown>): Promise<void>;
		filters(): Promise<Record<string, Record<string, number>>>;
		debouncedSearch(
			q: string | null,
			o: { filters?: Record<string, string> },
			ms?: number
		): Promise<{ results: Hit[] } | null>;
		search(q: string | null, o: { filters?: Record<string, string> }): Promise<{ results: Hit[] }>;
	}

	// Turkish without Turkish letters. Pagefind already ignores the marks on ç ğ ö ş ü â î û, but treats
	// "ı" as its own letter and lowercases "I" to "i". Each article page therefore carries a hidden ASCII
	// copy of its text (after a "⸻" marker), and the query is searched as typed and in ASCII.
	const ASCII: Record<string, string> = { ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' };
	const turkishLower = (s: string) => s.toLocaleLowerCase('tr');
	const asciify = (s: string) => turkishLower(s).replace(/[çğıöşüâîû]/g, (c) => ASCII[c]);
	const norm = (word: string) => asciify(word).replace(/[^a-z0-9]/g, '');
	const COPY_MARK = '⸻';

	const escapeHtml = (s: string) =>
		s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

	/**
	 * The excerpt is always built from the original text (Pagefind's own can be ASCII, or run into the
	 * copy). Around the best-scoring match; a match in the copy is mapped to the same occurrence of that
	 * word in the original, since the copy has the original's words in the same order. Falls back to
	 * Pagefind's excerpt if the page has no copy or the word can't be found.
	 */
	function turkishExcerpt(d: ResultData): string {
		const words = d.content.split(/\s+/);
		const mark = words.lastIndexOf(COPY_MARK);
		if (mark < 0 || !d.weighted_locations.length) return d.excerpt;
		const best = (ls: { location: number; balanced_score: number }[]) =>
			ls.reduce((a, b) => (b.balanced_score > a.balanced_score ? b : a)).location;
		const inOriginal = d.weighted_locations.filter((w) => w.location < mark);
		let hit: number;
		if (inOriginal.length) {
			hit = best(inOriginal);
		} else {
			const inCopy = best(d.weighted_locations);
			const target = norm(words[inCopy]);
			const nth = words.slice(mark + 1, inCopy).filter((w) => norm(w) === target).length;
			const at = words.slice(0, mark).flatMap((w, i) => (norm(w) === target ? [i] : []));
			if (!at.length) return d.excerpt;
			hit = at[Math.min(nth, at.length - 1)];
		}
		const original = words.slice(0, mark);
		const matched = new Set(d.locations.map((l) => norm(words[l])));
		const from = Math.max(0, hit - 12);
		const to = Math.min(original.length, hit + 14);
		const html = original
			.slice(from, to)
			.map((w) => (matched.has(norm(w)) ? `<mark>${escapeHtml(w)}</mark>` : escapeHtml(w)))
			.join(' ');
		return `${from > 0 ? '… ' : ''}${html}${to < original.length ? ' …' : ''}`;
	}

	const FILTERS = [
		{ key: 'yil', label: 'Yıl' },
		{ key: 'kategori', label: 'Konu' },
		{ key: 'yazar', label: 'Yazar' }
	] as const;
	const PAGE = 20;

	let pagefind: Pagefind | null = $state(null);
	let failed = $state(false);
	let query = $state('');
	let selected: Record<string, string> = $state({ yil: '', kategori: '', yazar: '' });
	let available: Record<string, Record<string, number>> = $state({});
	let hits: Hit[] = $state([]);
	let shown: ResultData[] = $state([]);
	let searched = $state(false);
	let latest = 0; // number of the most recent search, so an older one can't overwrite it

	onMount(async () => {
		query = new URL(location.href).searchParams.get('q') ?? '';
		try {
			// Built by Pagefind after `vite build`; not part of the Vite bundle, so neither Vite nor
			// TypeScript should try to resolve it.
			const indexUrl = '/pagefind/pagefind.js';
			const pf = (await import(/* @vite-ignore */ indexUrl)) as Pagefind;
			await pf.options({ excerptLength: 28 });
			available = await pf.filters();
			pagefind = pf;
			if (query) run();
		} catch {
			failed = true;
		}
	});

	async function run() {
		if (!pagefind) return;
		const id = ++latest;
		// Turkish lowercasing turns "I" into "ı"; only right if the query is written in Turkish letters.
		const typed = query.trim();
		const q = /[çğıöşüâîûÇĞİÖŞÜÂÎÛ]/.test(typed) ? turkishLower(typed) : typed.toLowerCase();
		const filters = Object.fromEntries(Object.entries(selected).filter(([, v]) => v));
		history.replaceState(history.state, '', typed ? `?q=${encodeURIComponent(typed)}` : location.pathname);
		if (!q && !Object.keys(filters).length) {
			hits = [];
			shown = [];
			searched = false;
			return;
		}
		const r = await pagefind.debouncedSearch(q || null, { filters }, 200);
		if (!r) return; // a newer search replaced this one
		let results = r.results;
		const alt = asciify(q);
		if (q && alt !== q) {
			// keep the hit from the query as typed when both find a page: its excerpt is from the original
			const extra = await pagefind.search(alt, { filters });
			const seen = new Set(results.map((h) => h.id));
			results = [...results, ...extra.results.filter((h) => !seen.has(h.id))].sort((a, b) => b.score - a.score);
		}
		const data = await load(results.slice(0, PAGE));
		if (id !== latest) return;
		hits = results;
		shown = data;
		searched = true;
	}

	async function load(page: Hit[]): Promise<ResultData[]> {
		const data = await Promise.all(page.map((h) => h.data()));
		return data.map((d) => ({ ...d, excerpt: turkishExcerpt(d) }));
	}

	async function more() {
		const next = await load(hits.slice(shown.length, shown.length + PAGE));
		shown = [...shown, ...next];
	}

	const sortedValues = (key: string) =>
		Object.entries(available[key] ?? {}).sort(([a], [b]) =>
			key === 'yil' ? Number(b) - Number(a) : a.localeCompare(b, 'tr')
		);
</script>

<Seo title="Ara · Sızıntı Arşivi" description="Sızıntı dergisinin bütün yazılarında arama." />

<svelte:head>
	<meta name="robots" content="noindex" />
</svelte:head>

<main class="page-wrap page-narrow">
	<h1 class="page-title">Ara</h1>
	<p class="page-lede">Arşive yüklenen bütün yazıların metninde arayın.</p>

	<form class="search" role="search" onsubmit={(e) => e.preventDefault()}>
		<label class="visually-hidden" for="q">Aranacak kelime</label>
		<input
			id="q"
			type="search"
			bind:value={query}
			oninput={run}
			placeholder="örneğin: böbrek, deprem, sükût"
			autocomplete="off"
		/>
		<div class="filters">
			{#each FILTERS as f (f.key)}
				<label>
					<span>{f.label}</span>
					<select bind:value={selected[f.key]} onchange={run} disabled={!pagefind}>
						<option value="">Tümü</option>
						{#each sortedValues(f.key) as [value, count] (value)}
							<option {value}>{value} ({count})</option>
						{/each}
					</select>
				</label>
			{/each}
		</div>
	</form>

	{#if failed}
		<p class="notice">Arama dizini bulunamadı. Arama, sitenin derlenmiş hâlinde çalışır (npm run build).</p>
	{:else if searched}
		<p class="count">{hits.length ? `${hits.length} sonuç` : 'Sonuç bulunamadı.'}</p>
		<ol class="results">
			{#each shown as r (r.url)}
				<li>
					<a class="title" href={r.url}>{r.meta.title ?? r.url}</a>
					<span class="meta">{[r.meta.issue, r.meta.pages, r.meta.author].filter(Boolean).join(' · ')}</span>
					<!-- trusted: excerpt from our own pages (Pagefind's, or rebuilt with escaped words), <mark> around matches -->
					<p class="excerpt">{@html r.excerpt}</p>
				</li>
			{/each}
		</ol>
		{#if shown.length < hits.length}
			<button type="button" class="more" onclick={more}>Daha fazla göster</button>
		{/if}
	{/if}
</main>

<style>
	.search input {
		width: 100%;
		padding: 0.7rem 0.9rem;
		font: inherit;
		font-size: 1.2rem;
		color: var(--ink);
		background: var(--paper);
		border: 2px solid var(--ink);
		border-radius: 0;
	}
	.search input:focus {
		outline: 3px solid var(--red);
		outline-offset: 1px;
	}
	.filters {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem 1.25rem;
		margin-top: 0.9rem;
	}
	.filters label {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		font-family: var(--display);
		font-variant: small-caps;
		letter-spacing: 0.06em;
		color: var(--muted);
	}
	.filters select {
		font: inherit;
		font-variant: normal;
		letter-spacing: normal;
		color: var(--ink);
		background: var(--paper);
		border: 1px solid var(--rule);
		padding: 0.25rem 0.4rem;
		max-width: 14rem;
	}
	.notice,
	.count {
		margin: 1.5rem 0 0.75rem;
		color: var(--muted);
	}
	.results {
		list-style: none;
		margin: 0;
		padding: 0;
		border-top: 2px solid var(--ink);
	}
	.results li {
		display: flex;
		flex-direction: column;
		padding: 0.9rem 0;
		border-bottom: 1px solid var(--rule);
	}
	.title {
		font-family: var(--display);
		font-weight: 600;
		font-size: 1.2rem;
		line-height: 1.3;
		color: inherit;
		text-decoration: none;
	}
	.title:hover {
		color: var(--red);
	}
	.meta {
		font-size: 0.92rem;
		color: var(--muted);
	}
	.excerpt {
		margin: 0.35rem 0 0;
		font-size: 1rem;
	}
	.excerpt :global(mark) {
		background: transparent;
		color: var(--red);
		font-weight: 600;
	}
	.more {
		margin-top: 1.25rem;
		font: inherit;
		font-family: var(--display);
		padding: 0.5rem 1rem;
		background: var(--red);
		color: var(--red-ink);
		border: 0;
		cursor: pointer;
	}
	.visually-hidden {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip: rect(0 0 0 0);
		white-space: nowrap;
	}
</style>
