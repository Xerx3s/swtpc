<script lang="ts">
	import Button from '@smui/button';
	import Card, { ActionButtons, Actions, Content, Media } from '@smui/card';
	import Panels from '#lib/Panels.svelte';
	import { app } from '#lib/state.svelte.ts';
	import { wiki } from '#lib/wiki.ts';

	const WIKIMEDIA = 'https://upload.wikimedia.org/wikipedia/commons';

	/** "simple": also has a prediction in the simple view. */
	const methods = [
		{
			id: 'flocculation',
			wiki: 'flocculation',
			simple: true,
			optimize: true,
			name: 'Flocculation',
			image: '/flocculation.png',
			description: 'Treatment Process to remove small particles and colloides from water.'
		},
		{
			id: 'bsf',
			wiki: 'biosand-filtration',
			simple: true,
			optimize: true,
			name: 'Biosand Filtration',
			image: '/bsf.png',
			description: 'Treatment Process to reduce pathogens and nitrate concentration in water.'
		},
		{
			id: 'sodis',
			wiki: 'sodis',
			simple: true,
			optimize: false,
			name: 'SODIS',
			image: `${WIKIMEDIA}/6/67/Indonesia-sodis-gross.jpg`,
			description: 'Treatment Process to reduce pathogens in water.'
		},
		{
			id: 'aaa',
			wiki: 'aaa',
			simple: false,
			optimize: false,
			name: 'Activated Alumina Adsorption',
			image: `${WIKIMEDIA}/c/c8/Active_Al2O3.jpg`,
			description: 'Treatment Process to reduce fluoride concentration in water.'
		}
	];
</script>

<svelte:head><title>Treatment Methods – SWTPC</title></svelte:head>

<Panels>
	{#each methods as method (method.id)}
		<Card style="margin: 1em; flex: 1 1 45%; min-width: min(20em, 100%)">
			<Media aspectRatio="16x9" style="background-image: url({method.image})" />
			<Content>
				<h6 style="margin: 0">{method.name}</h6>
				{method.description}
			</Content>
			<Actions>
				<ActionButtons>
					<Button href={wiki.method(method.wiki)} target="_blank" rel="noreferrer">
						Description
					</Button>
					{#if app.advanced || method.simple}
						<Button href="/methods/{method.id}/predict">Predict</Button>
					{/if}
					{#if app.advanced && method.optimize}
						<Button href="/methods/{method.id}/optimize">Optimize</Button>
					{/if}
				</ActionButtons>
			</Actions>
		</Card>
	{/each}
</Panels>
