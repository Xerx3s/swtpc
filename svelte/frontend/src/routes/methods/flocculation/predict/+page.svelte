<script lang="ts">
	import PredictionPage from '#lib/PredictionPage.svelte';

	import { wiki } from '#lib/wiki.ts';
	import Advanced from './advanced.svelte';
	import Simple from './simple.svelte';
</script>

<PredictionPage
	title="Flocculation Prediction"
	wiki={wiki.method('flocculation')}
	{Simple}
	{Advanced}
>
	Please enter the required parameters. <br />
	You will then be presented with the expected final values that are possible based on the treatment method
	and the entered input parameters.
</PredictionPage>
