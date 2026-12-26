<script lang="ts">
	import { analyzeAdvanced, type AdvancedInput, type Analysis } from '#lib/analysis.ts';
	import AnalysisResult from '#lib/AnalysisResult.svelte';
	import Field from '#lib/Field.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import { app } from '#lib/state.svelte.ts';
	import SubmitButton from '#lib/SubmitButton.svelte';

	let water = $state<AdvancedInput>({
		turbidity: 4,
		ph: 7.5,
		ec: 400,
		tds: 200,
		nitrate: 0,
		arsenic: 0,
		fluoride: 0,
		tvc: 0,
		coliforms: 0,
		ecoli: 0
	});
	let analysis = $state.raw<Analysis | null>(null);

	function analyze() {
		analysis = analyzeAdvanced(water);
		app.treatments = analysis.treatments.length > 0 ? analysis.treatments : null;
	}
</script>

<Panels>
	<Panel title="Indicator Parameters">
		<Field bind:value={water.turbidity} label="Turbidity" unit="NTU" />
		<Field bind:value={water.ph} label="pH-Value" step={0.1} />
		<Field bind:value={water.ec} label="Electrical Conductivity" unit="µS/cm" />
		<Field bind:value={water.tds} label="Total dissolved Solids" unit="mg/l" />
	</Panel>
	<Panel title="Anorganic Parameters">
		<Field bind:value={water.nitrate} label="Nitrate" unit="mg/l" step={0.1} />
		<Field bind:value={water.arsenic} label="Arsenic" unit="mg/l" step={0.001} />
		<Field bind:value={water.fluoride} label="Fluoride" unit="mg/l" step={0.1} />
	</Panel>
	<Panel title="Organic Parameters">
		<Field bind:value={water.tvc} label="Total Viable Count" unit="cfu/ml" />
		<Field bind:value={water.coliforms} label="Coliform Bacteria" unit="1/100ml" />
		<Field bind:value={water.ecoli} label="E.Coli" unit="1/100ml" />
	</Panel>
</Panels>

<SubmitButton label="Analyze" onclick={analyze} />
<AnalysisResult {analysis} />
