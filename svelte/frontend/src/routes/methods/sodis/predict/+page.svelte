<script lang="ts">
	import PredictionPage from '#lib/PredictionPage.svelte';
	import { app } from '#lib/state.svelte.ts';
	import { wiki } from '#lib/wiki.ts';
	import Advanced from './advanced.svelte';
	import Simple from './simple.svelte';
</script>

<PredictionPage
	title="Solar Disinfection Prediction"
	wiki={wiki.method('sodis')}
	{Simple}
	{Advanced}
>
	Select your location. To do so, please click on the map or enter the city and country below. <br
	/>
	If the correct city is not displayed on the map, click the search button again. The map will then automatically
	switch to the next city of the same name. <br />
	Please also select the time at which the disinfection will be started. <br />
	{#if app.advanced}
		Optionally, select the desired logarithmic disinfection. A value of 1 corresponds to a pathogen
		reduction of 90 %, 2 of 99 %, etc. The actual reduction required always depends on the raw water
		used, but a value of 4 should not be undercut if possible.
	{/if}
</PredictionPage>
