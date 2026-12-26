<script lang="ts">
	import type * as Leaflet from 'leaflet';
	import 'leaflet/dist/leaflet.css';
	import iconUrl from 'leaflet/dist/images/marker-icon.png';
	import iconRetinaUrl from 'leaflet/dist/images/marker-icon-2x.png';
	import shadowUrl from 'leaflet/dist/images/marker-shadow.png';
	import { onMount } from 'svelte';
	import { app } from '#lib/state.svelte.ts';
	import { describePlace } from '#lib/geocoding.ts';

	const ZOOM = 13;

	let element: HTMLElement;
	let L: typeof Leaflet;
	let map = $state.raw<Leaflet.Map>();
	let marker: Leaflet.Marker;

	onMount(() => {
		let removed = false;
		// Leaflet only works in the browser, so it must not be loaded on the server.
		import('leaflet').then((module) => {
			if (removed) return;
			L = module.default ?? module;
			const start: Leaflet.LatLngTuple = [app.location.lat, app.location.lng];
			const icon = L.icon({
				...L.Icon.Default.prototype.options,
				iconUrl,
				iconRetinaUrl,
				shadowUrl
			} as Leaflet.IconOptions);
			const created = L.map(element).setView(start, ZOOM);
			L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
				attribution:
					'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
			}).addTo(created);
			marker = L.marker(start, { icon }).addTo(created);
			created.on('click', ({ latlng }) => select(latlng.lat, latlng.lng));
			map = created;
		});
		return () => {
			removed = true;
			map?.remove();
		};
	});

	async function select(lat: number, lng: number) {
		app.location = { lat, lng, city: '', country: '' };
		const place = await describePlace(lat, lng);
		// Ignore the answer if the user has already clicked somewhere else.
		if (app.location.lat === lat && app.location.lng === lng) Object.assign(app.location, place);
	}

	$effect(() => {
		const { lat, lng } = app.location;
		if (!map) return;
		marker.setLatLng([lat, lng]);
		if (!map.getBounds().contains([lat, lng])) map.setView([lat, lng], ZOOM);
	});
</script>

<div bind:this={element}></div>

<style>
	div {
		height: 300px;
		z-index: 0;
	}
</style>
