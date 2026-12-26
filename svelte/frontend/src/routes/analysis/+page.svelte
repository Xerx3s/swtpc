<script lang="ts">
	import { app } from '#lib/state.svelte.ts';
	import Advanced from './advanced.svelte';
	import Simple from './simple.svelte';
</script>

<svelte:head><title>Online Water Analysis – SWTPC</title></svelte:head>

<h5>Online Water Analysis Tool</h5>
<p>
	You are at the Online Water Analysis Tools.<br />
	Please fill in the form below and click the analysis button.<br />
	Afterwards a combination of treatment methods will be suggested to you.
</p>

{#if app.advanced}
	<Advanced />
{:else}
	<Simple />
{/if}
