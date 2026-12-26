<script lang="ts">
	import Checkbox from '@smui/checkbox';
	import FormField from '@smui/form-field';
	import { analyzeSimple, type Analysis, type SimpleInput } from '#lib/analysis.ts';
	import AnalysisResult from '#lib/AnalysisResult.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import { app } from '#lib/state.svelte.ts';
	import SubmitButton from '#lib/SubmitButton.svelte';
	import TurbiditySlider from '#lib/TurbiditySlider.svelte';

	let water = $state<SimpleInput>({
		turbidity: 0,
		organicMaterial: false,
		salts: false,
		nitrate: false,
		coliforms: false,
		arsenic: false,
		fluoride: false
	});
	let analysis = $state.raw<Analysis | null>(null);

	function analyze() {
		analysis = analyzeSimple(water);
		app.treatments = analysis.treatments.length > 0 ? analysis.treatments : null;
	}
</script>

{#snippet option(name: Exclude<keyof SimpleInput, 'turbidity'>, text: string)}
	<FormField>
		<Checkbox bind:checked={water[name]} />
		{#snippet label()}{text}{/snippet}
	</FormField>
{/snippet}

<Panels>
	<Panel title="Turbidity"><TurbiditySlider bind:value={water.turbidity} /></Panel>
	<Panel title="Taste or Smell">
		{@render option('organicMaterial', 'Earthy or Musty')}
		{@render option('salts', 'Salty')}
	</Panel>
	<Panel title="Anomalies">
		{@render option('nitrate', 'Blue Baby Syndrome')}
		{@render option('coliforms', 'Cases of Diarrhea or Stomach Pain')}
		{@render option('arsenic', 'Excessive Hornification of Skin')}
		{@render option('fluoride', 'Discoloration of Teeth and/or frequent bone fractures')}
	</Panel>
</Panels>

<SubmitButton label="Analyze" onclick={analyze} />
<AnalysisResult {analysis} />
