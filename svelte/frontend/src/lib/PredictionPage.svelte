<!-- Heading and introduction of a method, followed by the simple or the advanced form. -->
<script lang="ts">
	import type { Component, Snippet } from 'svelte';
	import ExternalLink from '#lib/ExternalLink.svelte';
	import { app } from '#lib/state.svelte.ts';

	interface Props {
		title: string;
		wiki: string;
		Simple: Component;
		Advanced: Component;
		children: Snippet;
	}
	let { title, wiki, Simple, Advanced, children }: Props = $props();
</script>

<svelte:head><title>{title} – SWTPC</title></svelte:head>

<h5>{title}</h5>
<p>
	For more information on the treatment method, see the
	<ExternalLink href={wiki}>knowledge base entry</ExternalLink>.
</p>
<p>{@render children()}</p>

{#if app.advanced}
	<Advanced />
{:else}
	<Simple />
{/if}
