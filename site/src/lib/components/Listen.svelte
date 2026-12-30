<script lang="ts">
	// The recording of an article. Only markup and style: static/listen.js makes it work, because the site
	// ships no framework JavaScript. Without JavaScript the browser's own player is shown.
	import type { ArticlePage } from '#lib/server/pages.js';

	let {
		recording,
		title,
		issue,
		minutes
	}: { recording: NonNullable<ArticlePage['recording']>; title: string; issue: number; minutes: number | null } =
		$props();
</script>

<svelte:head>
	{#if 'src' in recording}<script type="module" src="/listen.js"></script>{/if}
</svelte:head>

{#if 'link' in recording}
	<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -- another site -->
	<a class="listen outside" href={recording.link}>
		<span class="play">
			<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" /></svg>
		</span>
		<span class="invite"><strong>SoundCloud’da dinle</strong><small>{minutes} dakika</small></span>
	</a>
{:else}
	<section
		class="listen"
		aria-label="Yazıyı dinle"
		data-seconds={recording.seconds}
		data-title={title}
		data-issue="{issue}. sayı"
	>
		<audio src={recording.src} preload="none"></audio>
		<button class="play" type="button" aria-label="Dinle: {title}">
			<svg viewBox="0 0 24 24" aria-hidden="true">
				<path class="icon-play" d="M7 4.5v15l12.5-7.5z" />
				<path class="icon-pause" d="M6 4.5h4.2v15H6zM13.8 4.5H18v15h-4.2z" />
			</svg>
		</button>
		<span class="invite"><strong>Bu yazıyı dinle</strong><small>{minutes} dakika{recording.part ? ` · ${recording.part}` : ''}</small></span>
		<button class="small back control" type="button" aria-label="15 saniye geri">−15</button>
		<input class="control" type="range" min="0" max={recording.seconds} step="1" value="0" aria-label="Konum" />
		<span class="clock control"></span>
		<button class="small speed control" type="button" aria-label="Hız: 1">1×</button>
		<p class="failed" role="status" hidden>Ses dosyası açılamadı.</p>
		<noscript><audio src={recording.src} controls preload="none"></audio></noscript>
	</section>
{/if}

<style>
	.listen {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		margin: 0 0 2rem;
		padding: 0.6rem 0.75rem;
		background: var(--paper-2);
		border-left: 3px solid var(--red);
	}
	/* Once playing, the bar stays in view while the reader follows the text. */
	.listen:global(.started) {
		position: sticky;
		top: 0;
		z-index: 5;
		box-shadow: 0 0.5rem 1rem -0.75rem rgb(0 0 0 / 0.45);
	}
	button {
		cursor: pointer;
	}
	button:focus-visible,
	input:focus-visible {
		outline: 2px solid var(--blue);
		outline-offset: 2px;
	}
	.play {
		flex: none;
		display: grid;
		place-items: center;
		width: 2.75rem;
		height: 2.75rem;
		background: var(--red);
		color: var(--red-ink);
	}
	.play svg {
		width: 1.5rem;
		fill: currentColor;
	}
	/* listen.js sets .started at the first play and .playing while it plays. */
	.listen:not(:global(.started)) .control,
	.listen:global(.started) .invite,
	.listen:not(:global(.playing)) .icon-pause,
	.listen:global(.playing) .icon-play {
		display: none;
	}
	.outside {
		color: inherit;
		text-decoration: none;
	}
	.outside:hover strong {
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}
	@media (scripting: none) {
		button.play {
			display: none;
		}
	}
	noscript {
		flex-basis: 100%;
	}
	.invite {
		display: flex;
		flex-direction: column;
		line-height: 1.3;
	}
	.invite strong {
		font-family: var(--display);
		font-weight: 600;
	}
	.invite small {
		font-size: 0.92rem;
		color: var(--muted);
	}
	.small {
		flex: none;
		min-width: 2.75rem;
		min-height: 2.75rem;
		font-family: var(--display);
		font-size: 0.95rem;
		font-variant-numeric: lining-nums tabular-nums;
		color: var(--red);
	}
	.clock {
		flex: none;
		font-size: 0.92rem;
		font-variant-numeric: lining-nums tabular-nums;
		color: var(--muted);
	}
	input {
		flex: 1 1 4rem;
		min-width: 0;
		height: 2.75rem;
		appearance: none;
		background: linear-gradient(to right, var(--red) var(--done, 0%), var(--rule) var(--done, 0%)) center / 100% 4px no-repeat;
		cursor: pointer;
	}
	input::-webkit-slider-thumb {
		appearance: none;
		width: 0.9rem;
		height: 0.9rem;
		border-radius: 50%;
		background: var(--red);
	}
	input::-moz-range-thumb {
		width: 0.9rem;
		height: 0.9rem;
		border: 0;
		border-radius: 50%;
		background: var(--red);
	}
	.failed {
		flex-basis: 100%;
		margin: 0;
		color: var(--red);
	}
	@media (max-width: 30rem) {
		.listen:global(.started) {
			gap: 0.35rem;
			padding-inline: 0.4rem;
		}
		.clock {
			font-size: 0.8rem;
		}
		.small {
			min-width: 2.25rem;
		}
	}
</style>
