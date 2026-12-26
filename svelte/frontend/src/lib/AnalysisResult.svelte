<script lang="ts">
	import DataTable, { Body, Cell, Head, Row } from '@smui/data-table';
	import type { Analysis } from '#lib/analysis.ts';
	import ExternalLink from '#lib/ExternalLink.svelte';
	import Results from '#lib/Results.svelte';

	let { analysis }: { analysis: Analysis | null } = $props();

	const request = $derived(analysis && Promise.resolve(analysis));
</script>

{#snippet links(entries: { name: string; wiki: string }[])}
	{#each entries as entry, i (entry.name)}{i > 0 ? ', ' : ''}<ExternalLink href={entry.wiki}>
			{entry.name}
		</ExternalLink>{/each}
{/snippet}

<Results title="Results" {request}>
	{#snippet children({ problems, treatments })}
		{#if treatments.length === 0}
			<div>No treatment required.</div>
		{:else}
			<div>
				To reduce {@render links(problems)} following concept has to be realised: {@render links(
					treatments
				)}
			</div>
			<div>
				To obtain the best possible treatment result, the sequence of treatment steps should
				correspond to the following table:
			</div>
			<DataTable table$aria-label="Results" style="max-width: 100%">
				<Head>
					<Row>
						<Cell numeric>Order</Cell>
						<Cell style="white-space: normal">Treatment Method</Cell>
						<Cell style="white-space: normal">Further Information</Cell>
					</Row>
				</Head>
				<Body>
					{#each treatments as step (step.id)}
						<Row>
							<Cell numeric>{step.order}</Cell>
							<Cell style="white-space: normal">
								{#if step.page}<a href={step.page}>{step.name}</a>{:else}{step.name}{/if}
							</Cell>
							<Cell><ExternalLink href={step.wiki}>Wiki</ExternalLink></Cell>
						</Row>
					{/each}
				</Body>
			</DataTable>
			<div>
				A new row below the top navigation bar is now visible. It contains all required treatment
				steps in the correct order. You can click on the individual methods to go to the respective
				prediction models.
			</div>
		{/if}
	{/snippet}
</Results>
