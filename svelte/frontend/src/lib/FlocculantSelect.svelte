<script lang="ts">
	import LinearProgress from '@smui/linear-progress';
	import Select, { Option } from '@smui/select';
	import { getFlocculants } from '#lib/api.ts';

	let { value = $bindable() }: { value: string } = $props();

	const flocculants = getFlocculants();
</script>

{#await flocculants}
	<LinearProgress indeterminate aria-label="Loading" />
{:then names}
	<Select bind:value label="Flocculant" style="width: 100%">
		{#each names as name (name)}
			<Option value={name}>{name}</Option>
		{/each}
	</Select>
{:catch}
	<p role="alert">The list of flocculants could not be loaded. {value} is used.</p>
{/await}
