<script lang="ts">
	import { post } from '#lib/api.ts';
	import ExternalLink from '#lib/ExternalLink.svelte';
	import Field from '#lib/Field.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import Results from '#lib/Results.svelte';
	import ResultTable from '#lib/ResultTable.svelte';
	import SubmitButton from '#lib/SubmitButton.svelte';
	import { wiki } from '#lib/wiki.ts';

	/** Share of the pathogens that is removed by the filter. */
	const PATHOGEN_REDUCTION = 0.9;

	let filter = $state({
		diameter: 40,
		material_height: 50,
		mean_grain_diameter: 0.2,
		mean_flow: 20,
		mean_pause: 12,
		time_schmutzdecke: 14,
		initial_turbidity: 30
	});
	let viableCount = $state(1000);
	let request = $state.raw<Promise<{ turbidity: string; viableCount: number }> | null>(null);

	async function predict() {
		const remaining = Math.round((1 - PATHOGEN_REDUCTION) * viableCount);
		const result = await post<{ final_turbidity: number }>('bsf/', filter);
		return { turbidity: result.final_turbidity.toFixed(0), viableCount: remaining };
	}
</script>

<Panels>
	<Panel title="Indicator Parameter">
		<Field
			bind:value={filter.initial_turbidity}
			label="Initial Turbidity"
			unit="NTU"
			step={1}
			help="Initial turbidity of the raw water used"
		/>
		<Field
			bind:value={viableCount}
			label="Initial Total Viable Count"
			unit="cfu/100ml"
			step={1}
			help="Indicator for the pathogen load of the raw water"
		/>
	</Panel>
	<Panel title="Filter Parameter">
		<Field
			bind:value={filter.diameter}
			label="Diameter"
			unit="cm"
			step={1}
			help="Diameter of the bucket used for the construction of the biosand filter."
		/>
		<Field
			bind:value={filter.material_height}
			label="Material Height"
			unit="cm"
			step={0.1}
			help="Height of the filled sand layer"
		/>
		<Field
			bind:value={filter.mean_grain_diameter}
			label="Mean Grain Diameter"
			unit="mm"
			step={0.05}
			help="Mean grain diameter of the sand used"
		/>
	</Panel>
	<Panel title="Filtration Process Parameter">
		<Field
			bind:value={filter.mean_flow}
			label="Mean Flow"
			unit="l/h"
			step={1}
			help="Mean flow rate when using the filter."
		/>
		<Field
			bind:value={filter.mean_pause}
			label="Duration of daily Pause Time"
			unit="h/d"
			step={1}
			help="Total pause time over one day of use."
		/>
		<Field
			bind:value={filter.time_schmutzdecke}
			label="Time since last Scraping of Schmutzdecke"
			unit="d"
			step={1}
			help="Days that the schmutzdecke could develop again since the last surface scraping."
		/>
	</Panel>
</Panels>

<SubmitButton label="Predict" onclick={() => (request = predict())} />

<Results title="Prediction" {request}>
	{#snippet children(result)}
		<div>
			Based on the given input parameters, a residual turbidity of {result.turbidity} NTU is expected
			after treatment of the water by biosand filtration. Pathogens should have been reduced to a total
			viable count of {result.viableCount} cfu/100ml.
			{#if result.viableCount > 99}
				This is still a high value considering that the WHO guidelines set a value of 0 cfu/100ml.
				If problems that can be attributed to pathogens continue to occur, another disinfection step
				such as <ExternalLink href={wiki.method('sodis')}>SODIS</ExternalLink> or
				<ExternalLink href={wiki.method('chlorination')}>chlorination</ExternalLink> should be integrated.
			{/if}
		</div>
		<ResultTable
			rows={[
				['Final turbidity (in NTU)', result.turbidity],
				['Final total viable count (in cfu/100ml)', result.viableCount]
			]}
		/>
	{/snippet}
</Results>
