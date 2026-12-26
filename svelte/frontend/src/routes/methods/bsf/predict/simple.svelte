<script lang="ts">
	import Checkbox from '@smui/checkbox';
	import FormField from '@smui/form-field';
	import { post } from '#lib/api.ts';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import Results from '#lib/Results.svelte';
	import SubmitButton from '#lib/SubmitButton.svelte';
	import TurbiditySlider from '#lib/TurbiditySlider.svelte';

	const ASSUMPTIONS = {
		diameter: 40, // cm
		material_height: 50, // cm
		mean_grain_diameter: 0.2, // mm
		mean_flow: 20, // l/h
		mean_pause: 12, // h/d
		time_schmutzdecke: 14 // d
	};
	const NTU_PER_LEVEL = 10;

	let turbidity = $state(0);
	let organicMaterial = $state(false);
	let request = $state.raw<Promise<{ final_turbidity: number }> | null>(null);

	function predict() {
		request = post('bsf/', { ...ASSUMPTIONS, initial_turbidity: turbidity * NTU_PER_LEVEL });
	}
</script>

<Panels>
	<Panel title="Turbidity"><TurbiditySlider bind:value={turbidity} /></Panel>
	<Panel title="Taste or Smell">
		<FormField>
			<Checkbox bind:checked={organicMaterial} />
			{#snippet label()}Earthy or Musty{/snippet}
		</FormField>
	</Panel>
</Panels>

<SubmitButton label="Analyze" onclick={predict} />

<Results title="Results" {request}>
	{#snippet children(result)}
		<div>
			Based on the given input parameters and the assumptions listed below, a residual turbidity of
			{result.final_turbidity.toFixed(0)} NTU is expected after treatment of the water by biosand filtration.
			{#if organicMaterial}
				Any pathogens present in the water should have been reduced by at least 90 %.
			{/if}
		</div>
		<div>
			Assumptions as follows: <br />
			- Bucket (diameter {ASSUMPTIONS.diameter} cm) filled with {ASSUMPTIONS.material_height} cm of fine
			sand. <br />
			- Last scraping of the schmutzdecke was {ASSUMPTIONS.time_schmutzdecke} days ago
		</div>
	{/snippet}
</Results>
