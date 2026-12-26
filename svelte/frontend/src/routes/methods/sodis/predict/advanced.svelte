<script lang="ts">
	import type { SodisForecast } from '#lib/api.ts';
	import Chart from '#lib/Chart.svelte';
	import Field from '#lib/Field.svelte';
	import SodisForm from '#lib/SodisForm.svelte';

	let targetLogReduction = $state(4);
</script>

<SodisForm {targetLogReduction}>
	{#snippet fields()}
		<Field
			bind:value={targetLogReduction}
			label="Target Logarithmic Disinfection"
			step={1}
			min={1}
			help="A value of 1 corresponds to a pathogen reduction of 90 %, 2 of 99 %, etc. The actual reduction required always depends on the raw water used, but a value of 4 should not be undercut if possible."
		/>
	{/snippet}
	{#snippet details({ result }: SodisForecast)}
		{const labels = $derived(result.time.map((time) => time.slice(11, 16)))}
		<Chart
			title="Disinfection"
			unit="log-steps"
			color="purple"
			{labels}
			values={result['Log Dis']}
		/>
		<Chart title="Radiation" unit="W/m²" color="red" {labels} values={result['actual Radiation']} />
		<Chart
			title="Ambient Temperature"
			unit="°C"
			color="green"
			{labels}
			values={result['Air Temp']}
		/>
		<Chart title="Cloud Coverage" unit="%" color="grey" {labels} values={result['total Clouds']} />
	{/snippet}
</SodisForm>
