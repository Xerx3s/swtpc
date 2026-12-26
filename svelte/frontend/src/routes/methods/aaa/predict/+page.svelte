<script lang="ts">
	import PredictionPage from '#lib/PredictionPage.svelte';

	import { wiki } from '#lib/wiki.ts';
	import Advanced from './advanced.svelte';
	import Simple from './simple.svelte';
</script>

<PredictionPage
	title="Activated Alumina Adsorption Dosage Recommendation"
	wiki={wiki.method('aaa')}
	{Simple}
	{Advanced}
>
	Please input the fluoride concentration present in your water and select your desired contact
	time.
</PredictionPage>
