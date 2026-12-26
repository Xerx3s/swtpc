<script lang="ts">
	import { aluminaDose } from '#lib/alumina.ts';
	import { ApiError, post } from '#lib/api.ts';
	import Field from '#lib/Field.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import Results from '#lib/Results.svelte';
	import ResultTable from '#lib/ResultTable.svelte';
	import SubmitButton from '#lib/SubmitButton.svelte';

	let water = $state({
		contact_time: 60,
		concentration: 10,
		concentration_chloride: 0,
		concentration_sulfate: 0,
		concentration_bicarbonate: 0,
		concentration_hydrogen_phosphate: 0,
		concentration_arsenic: 0
	});
	let dailyWater = $state(20);
	let volume = $state(10);
	let request = $state.raw<Promise<[string, string | number][]> | null>(null);

	async function predict(): Promise<[string, string | number][]> {
		// Keep the inputs that belong to this result, also if the user changes them meanwhile.
		const [concentration, time, liters, perDay] = [
			water.concentration,
			water.contact_time,
			volume,
			dailyWater
		];
		if (!(liters > 0) || !(perDay > 0)) {
			throw new ApiError('Daily water needs and process volume must be larger than 0.');
		}
		const { coverage } = await post<{ coverage: number | 'ERROR' }>('aaa/', water);
		if (coverage === 'ERROR' || coverage <= 0) {
			throw new ApiError(
				'No prediction is possible: there is no research data for this combination of fluoride concentration and contact time.'
			);
		}
		const dose = aluminaDose(concentration, coverage, liters, perDay);
		return [
			['Concentration (in mg/l)', concentration],
			['Contact Time (in min)', time],
			['Coverage (in mg/g)', coverage.toFixed(2)],
			[`Used activated alumina per process (in g/${liters}l)`, dose.perProcess.toFixed(0)],
			['Daily used activated alumina (in g/d)', dose.perDay.toFixed(0)]
		];
	}
</script>

<Panels>
	<Panel title="Initial Values">
		<Field
			bind:value={dailyWater}
			label="Daily water needs"
			unit="l/d"
			help="Enter the daily water needs"
		/>
		<Field
			bind:value={water.concentration}
			label="Initial Fluoride Concentration"
			unit="mg/l"
			help="Enter the initial fluoride concentration"
		/>
		<Field
			bind:value={water.contact_time}
			label="Contact Time"
			unit="min"
			help="Enter the desired contact time for the adsorption process"
		/>
		<Field bind:value={volume} label="Process Volume" unit="l" help="Enter the process volume" />
	</Panel>
	<Panel title="Competing Ions">
		<Field bind:value={water.concentration_chloride} label="Chloride concentration" unit="mg/l" />
		<Field bind:value={water.concentration_sulfate} label="Sulfate concentration" unit="mg/l" />
		<Field
			bind:value={water.concentration_bicarbonate}
			label="Bicarbonate concentration"
			unit="mg/l"
		/>
		<Field
			bind:value={water.concentration_hydrogen_phosphate}
			label="Hydrogen Phosphate concentration"
			unit="mg/l"
		/>
		<Field bind:value={water.concentration_arsenic} label="Arsenic concentration" unit="mg/l" />
	</Panel>
</Panels>

<SubmitButton label="Predict" onclick={() => (request = predict())} />

<Results title="Prediction" {request}>
	{#snippet children(rows)}
		<ResultTable {rows} />
	{/snippet}
</Results>
