<!-- Lets the user select ranges and asks the API for the best values within them. -->
<script lang="ts" module>
	export interface Parameter {
		id: string;
		name: string;
		unit: string;
		/** Selected range when the page is opened. */
		range: [number, number];
		step: number;
		minRange: number;
		/** Decimals in the results. */
		digits?: number;
	}
	export interface ParameterGroup {
		name: string;
		parameters: Parameter[];
	}
</script>

<script lang="ts">
	import LinearProgress from '@smui/linear-progress';
	import Slider from '@smui/slider';
	import { ApiError, get, post, type Bounds } from '#lib/api.ts';
	import ExternalLink from '#lib/ExternalLink.svelte';
	import Panel from '#lib/Panel.svelte';
	import { sliderRanges } from '#lib/ranges.ts';
	import Panels from '#lib/Panels.svelte';
	import Results from '#lib/Results.svelte';
	import ResultTable from '#lib/ResultTable.svelte';
	import SubmitButton from '#lib/SubmitButton.svelte';

	interface Props {
		title: string;
		wiki: string;
		boundsPath: string;
		optimizePath: string;
		/** Additional values for the API. */
		extra?: Record<string, string>;
		groups: ParameterGroup[];
		/** Additional sentence below the results. */
		note?: string;
	}
	let { title, wiki, boundsPath, optimizePath, extra = {}, groups, note }: Props = $props();

	type Result = Record<string, number | string>;

	const parameters = $derived(groups.flatMap((group) => group.parameters));
	let ranges = $state<Record<string, [number, number]>>({});
	let request = $state.raw<Promise<Result> | null>(null);

	/** The sliders reach from the smallest to the largest value of the research data. */
	async function loadBounds(): Promise<Bounds> {
		const known = await get<Bounds>(boundsPath);
		const bounds: Bounds = {};
		for (const { id, range, step, minRange } of parameters) {
			const { limits, selected } = sliderRanges(known[id], range, step, minRange);
			bounds[id] = limits;
			ranges[id] = selected;
		}
		return bounds;
	}
	const bounds = loadBounds();

	function optimize() {
		const data: Result = { ...extra };
		for (const [id, [min, max]] of Object.entries(ranges)) {
			data[`${id}_min`] = min;
			data[`${id}_max`] = max;
		}
		request = post<Result>(optimizePath, data);
	}

	function rows(result: Result): [string, string][] {
		const inputs = parameters
			.filter(({ id }) => id in result)
			.map(({ id, name, unit, digits = 0 }): [string, string] => [
				unit ? `${name} (in ${unit})` : name,
				Number(result[id]).toFixed(digits)
			]);
		return [...inputs, ['Final Turbidity (in NTU)', Number(result.final_turbidity).toFixed(0)]];
	}
</script>

<svelte:head><title>{title} – SWTPC</title></svelte:head>

<h5>{title}</h5>
<p>
	For more information on the treatment method, see the
	<ExternalLink href={wiki}>knowledge base entry</ExternalLink>.
</p>
<p>
	Define the possible areas where the necessary parameters are located by dragging the sliders. If
	you have specific values, narrow the selected range as much as possible.<br />
	As soon as you click the Optimize button, the processing will start and the results will be presented
	afterwards.<br />
	The results are the respective optimal parameters within the specified range. These have been selected
	with the aim of maximizing the cleaning performance.
</p>

{#await bounds}
	<LinearProgress indeterminate aria-label="Loading" />
{:then bounds}
	<Panels>
		{#each groups as group (group.name)}
			<Panel title={group.name}>
				{#each group.parameters as { id, name, unit, step, minRange } (id)}
					<div>
						{name}
						<Slider
							range
							bind:start={ranges[id][0]}
							bind:end={ranges[id][1]}
							min={bounds[id][0]}
							max={bounds[id][1]}
							{step}
							{minRange}
							discrete
							input$aria-label={name}
						/>
						Value: {ranges[id][0]} to {ranges[id][1]}
						{unit}
					</div>
				{/each}
			</Panel>
		{/each}
	</Panels>
	<SubmitButton label="Optimize" onclick={optimize} />
{:catch error}
	<p role="alert">
		{error instanceof ApiError ? error.message : 'The research data could not be loaded.'}
	</p>
{/await}

<Results title="Results" {request}>
	{#snippet children(result)}
		<div>
			The following table shows the results of the optimization. The optimum values for maximum
			cleaning performance were calculated in each case from the ranges given above. As can be seen,
			the turbidity should reduce from
			{Number(result.initial_turbidity).toFixed(0)} NTU to {Number(result.final_turbidity).toFixed(
				0
			)} NTU.
			{note}
		</div>
		<ResultTable rows={rows(result)} />
	{/snippet}
</Results>
