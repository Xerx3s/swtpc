<!-- Location, starting time and forecast of the solar disinfection. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import Button from '@smui/button';
	import Slider from '@smui/slider';
	import { get, post, type SodisForecast } from '#lib/api.ts';
	import Field from '#lib/Field.svelte';
	import { findPlaces, type Position } from '#lib/geocoding.ts';
	import Map from '#lib/Map.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import Results from '#lib/Results.svelte';
	import ResultTable from '#lib/ResultTable.svelte';
	import { app } from '#lib/state.svelte.ts';
	import SubmitButton from '#lib/SubmitButton.svelte';

	interface Props {
		targetLogReduction?: number;
		/** Additional input fields. */
		fields?: Snippet;
		/** Additional information about the forecast. */
		details?: Snippet<[SodisForecast]>;
	}
	let { targetLogReduction = 4, fields, details }: Props = $props();

	const WATER_TEMPERATURE = 18; // °C at the start

	let sun = $state({ rise: 0, set: 23 });
	let startingHour = $state(8);
	let searchMessage = $state('');
	let request = $state.raw<Promise<SodisForecast> | null>(null);

	let places: Position[] = [];
	let searchedFor = '';
	let placeIndex = 0;

	$effect(() => {
		const { lat, lng } = app.location;
		let outdated = false;
		get<{ rise: number; set: number }>(`sun_hours/?latitude=${lat}&longitude=${lng}`)
			.then((hours) => {
				if (outdated) return;
				// Behind the date line, the sun can set "before" it rises.
				sun = hours.rise < hours.set ? hours : { rise: 0, set: 23 };
				startingHour = Math.min(hours.rise + 1, sun.set);
			})
			.catch(() => {
				if (!outdated) sun = { rise: 0, set: 23 };
			});
		return () => {
			outdated = true;
		};
	});

	/** Goes to the place, or to the next one with the same name. */
	async function search() {
		searchMessage = '';
		const { city, country } = app.location;
		const query = `${city}|${country}`;
		try {
			if (query === searchedFor && places.length > 0) {
				placeIndex = (placeIndex + 1) % places.length;
			} else {
				places = await findPlaces({ city, country });
				searchedFor = query;
				placeIndex = 0;
			}
		} catch {
			searchMessage = 'The search is currently not available. Please click on the map.';
			return;
		}
		if (places.length === 0) searchMessage = 'City could not be found.';
		else Object.assign(app.location, places[placeIndex]);
	}

	function predict() {
		request = post<SodisForecast>('sodis/', {
			latitude: app.location.lat,
			longitude: app.location.lng,
			starting_hour: startingHour,
			water_temperature: WATER_TEMPERATURE,
			target_logdis: targetLogReduction
		});
	}
</script>

<Panels>
	<Panel><Map /></Panel>
</Panels>
<Panels>
	<Panel title="Location">
		{#if searchMessage}<div role="alert">{searchMessage}</div>{/if}
		<Field
			type="text"
			bind:value={app.location.city}
			label="City"
			help="Enter the city name of your location"
		/>
		<Field
			type="text"
			bind:value={app.location.country}
			label="Country"
			help="Enter the country name of your location"
		/>
		<Button onclick={search}>Search</Button>
	</Panel>
	<Panel title="Initial Values">
		{#key sun}
			<Slider
				bind:value={startingHour}
				min={sun.rise}
				max={sun.set}
				step={1}
				input$aria-label="Starting Hour"
			/>
		{/key}
		<Field
			bind:value={startingHour}
			label="Starting Hour"
			step={1}
			min={sun.rise}
			max={sun.set}
			help="Either use the slider or enter a value to define the starting hour. It is assumed that at the selected time the bottles filled with water are placed in direct sunlight."
		/>
		{@render fields?.()}
	</Panel>
</Panels>

<SubmitButton label="Predict" onclick={predict} />

<Results title="Prediction" {request}>
	{#snippet children(forecast)}
		<div style="white-space: pre-line">{forecast.message}</div>
		<ResultTable
			rows={[
				['Final log disinfection', (forecast.result['Log Dis'].at(-1) ?? 0).toFixed(1)],
				['Duration (in h)', forecast.duration.toFixed(2)]
			]}
		/>
		{@render details?.(forecast)}
	{/snippet}
</Results>
