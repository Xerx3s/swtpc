<script lang="ts">
	import 'chart.js/auto';
	import { Line } from 'svelte-chartjs';

	interface Props {
		title: string;
		unit: string;
		color: string;
		labels: string[];
		values: number[];
	}
	let { title, unit, color, labels, values }: Props = $props();
</script>

<div>
	<Line
		data={{ labels, datasets: [{ label: title, data: values, borderColor: color }] }}
		options={{
			responsive: true,
			maintainAspectRatio: false,
			plugins: { title: { display: true, text: title }, legend: { display: false } },
			scales: {
				x: { title: { display: true, text: 'Time (in hh:mm)' } },
				y: { title: { display: true, text: `${title} (in ${unit})` } }
			}
		}}
	/>
</div>

<style>
	div {
		position: relative;
		height: 18em;
	}
</style>
