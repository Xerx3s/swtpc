<script lang="ts">
	import type { Snippet } from 'svelte';
	import Paper, { Content, Title } from '@smui/paper';

	let { title, children }: { title?: string; children: Snippet } = $props();
</script>

<Paper style="margin: 1em; flex: 1 1 0; min-width: min(20em, 100%); box-sizing: border-box">
	{#if title}<Title>{title}</Title>{/if}
	<Content style="display: flex; flex-direction: column; gap: 1.25em; margin-top: 1em">
		{@render children()}
	</Content>
</Paper>
