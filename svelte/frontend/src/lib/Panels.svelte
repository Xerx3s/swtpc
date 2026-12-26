<!-- Places panels next to each other as long as there is enough room. -->
<script lang="ts">
	import type { Snippet } from 'svelte';

	let { children }: { children: Snippet } = $props();
</script>

<div>{@render children()}</div>

<style>
	div {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		align-items: stretch;
	}
</style>
