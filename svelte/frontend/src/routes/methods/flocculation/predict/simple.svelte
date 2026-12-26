<script lang="ts">
	import FlocculantSelect from '#lib/FlocculantSelect.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import TurbiditySlider from '#lib/TurbiditySlider.svelte';

	let turbidity = $state(0);
	let flocculant = $state('Moringa');
</script>

<Panels>
	<Panel title="Turbidity"><TurbiditySlider bind:value={turbidity} /></Panel>
	<Panel title="Flocculant Parameter"><FlocculantSelect bind:value={flocculant} /></Panel>
</Panels>

<Panels>
	<Panel title="Prediction">
		<div aria-live="polite">
			{#if turbidity === 0}
				No treatment to reduce turbidity is necessary.
			{:else if flocculant === 'Moringa'}
				Based on the indication of turbidity, a dose of {100 * turbidity} mg/l flocculant should be sufficient.
				The amount corresponds to about {turbidity / 2} dried and ground Moringa seed per liter of water.
			{:else if flocculant === 'MoringaKaktus'}
				{#if turbidity > 2}
					Dried and ground cactus clatodes can support flocculation with Moringa and increase
					flocculation activity. A combination of the two flocculants is particularly suitable for
					low to medium turbidity.
				{:else}
					Based on the indication of turbidity, a dose of {50 * turbidity} mg/l Moringa flocculant should
					be sufficient. The amount corresponds to about {turbidity / 4} Moringa seed per liter of water.
					In addition, about 50 mg/l of Cactus flocculant should be added to increase flocculation activity.
				{/if}
			{:else if flocculant === 'Kaktus'}
				{#if turbidity < 3}
					Dried and ground cactus clatodes are an effective flocculant only when turbidity is high.
				{:else}
					Based on the indication of turbidity, a dose of 100 mg/l flocculant should be sufficient.
				{/if}
			{/if}
		</div>
	</Panel>
</Panels>
