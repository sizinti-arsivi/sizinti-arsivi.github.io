<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { CoverImage } from '#lib/types.js';

	interface Props {
		id: string;
		cover: CoverImage;
		label: string; // e.g. "Ön kapak, Ocak 2000"
		children: Snippet; // what is shown on the page (the thumbnail)
	}

	let { id, cover, label, children }: Props = $props();
</script>

<!--
	Opens the full cover in a modal dialog. No framework JavaScript: the buttons use the browser's
	invoker commands (commandfor/command), Esc closes a modal dialog natively, and closedby="any"
	closes it on a click outside the image. A small fallback in app.html covers older browsers.
-->
<button type="button" class="trigger" commandfor={id} command="show-modal" aria-label="{label}: büyüt">
	{@render children()}
</button>

<dialog {id} class="cover-dialog" closedby="any" aria-label={label}>
	<button type="button" class="close" commandfor={id} command="close" aria-label="Kapat">
		<span aria-hidden="true">×</span>
	</button>
	<img src={cover.full.src} width={cover.full.width} height={cover.full.height} alt={label} loading="lazy" />
	<p class="caption">{label}<span>Kapatmak için × ya da Esc</span></p>
</dialog>

<style>
	.trigger {
		display: block;
		width: 100%;
		padding: 0;
		border: 0;
		background: none;
		cursor: zoom-in;
		color: inherit;
		font: inherit;
		text-align: inherit;
	}
	.cover-dialog {
		/* Tailwind's reset sets margin: 0 on everything; browsers center a modal dialog with margin: auto. */
		margin: auto;
		max-width: min(96vw, 60rem);
		max-height: 96vh;
		padding: 0;
		border: 0;
		background: transparent;
		overflow: visible;
	}
	.cover-dialog::backdrop {
		background: rgb(10 8 6 / 0.85);
	}
	.cover-dialog img {
		display: block;
		width: auto;
		height: auto;
		max-width: 96vw;
		max-height: calc(96vh - 3rem);
		margin: 0 auto;
		box-shadow: 0 10px 40px rgb(0 0 0 / 0.5);
	}
	.close {
		position: fixed;
		top: 0.75rem;
		right: 0.75rem;
		width: 3rem;
		height: 3rem;
		border-radius: 50%;
		border: 2px solid rgb(255 255 255 / 0.85);
		background: rgb(0 0 0 / 0.55);
		color: #fff;
		font-size: 2rem;
		line-height: 1;
		cursor: pointer;
		display: grid;
		place-items: center;
	}
	.close:hover,
	.close:focus-visible {
		background: #b0101a;
		outline: none;
	}
	.caption {
		margin: 0.6rem 0 0;
		text-align: center;
		color: #f2ece2;
		font-size: 0.95rem;
	}
	.caption span {
		margin-left: 0.75rem;
		color: #b9b1a4;
		font-size: 0.85rem;
	}
</style>
