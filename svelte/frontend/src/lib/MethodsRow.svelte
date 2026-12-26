<!-- The treatment steps of the last analysis as links. -->
<script lang="ts">
	import Button, { Group, Label } from '@smui/button';
	import type { Treatment } from '#lib/analysis.ts';
	import { app } from '#lib/state.svelte.ts';

	let { treatments }: { treatments: Treatment[] } = $props();

	const external = { target: '_blank', rel: 'noreferrer' };
</script>

<p>
	<b>Required treatment methods:</b>
	<Group variant="unelevated" style="display: flex">
		{#each treatments as step (step.id)}
			<Button
				variant="outlined"
				color="secondary"
				style="flex-grow: 1"
				href={step.page ?? step.wiki}
				{...step.page ? {} : external}
			>
				<Label>{step.shortName}</Label>
			</Button>
		{/each}
		<Button
			variant="outlined"
			color="secondary"
			style="flex-grow: 1; color: red"
			onclick={() => (app.treatments = null)}
		>
			<Label>Reset</Label>
		</Button>
	</Group>
</p>
