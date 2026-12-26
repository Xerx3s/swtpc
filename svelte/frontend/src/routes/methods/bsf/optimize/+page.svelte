<script lang="ts">
	import OptimizationPage, { type ParameterGroup } from '#lib/OptimizationPage.svelte';
	import { wiki } from '#lib/wiki.ts';

	const groups: ParameterGroup[] = [
		{
			name: 'Indicator Parameter',
			parameters: [
				{
					id: 'initial_turbidity',
					name: 'Initial Turbidity',
					unit: 'NTU',
					range: [5, 50],
					step: 1,
					minRange: 5
				}
			]
		},
		{
			name: 'Filter Parameter',
			parameters: [
				{ id: 'diameter', name: 'Diameter', unit: 'cm', range: [20, 30], step: 1, minRange: 1 },
				{
					id: 'material_height',
					name: 'Material Height',
					unit: 'cm',
					range: [5, 25],
					step: 0.5,
					minRange: 1
				},
				{
					id: 'mean_grain_diameter',
					name: 'Mean Grain Diameter',
					unit: 'mm',
					range: [0.15, 0.2],
					step: 0.01,
					minRange: 0.05,
					digits: 2
				}
			]
		},
		{
			name: 'Filtration Process Parameter',
			parameters: [
				{
					id: 'mean_flow',
					name: 'Mean Flow',
					unit: 'l/h',
					range: [1, 100],
					step: 0.01,
					minRange: 5
				},
				{
					id: 'mean_pause',
					name: 'Mean Pause Period',
					unit: 'h',
					range: [10, 24],
					step: 1,
					minRange: 1
				},
				{
					id: 'time_schmutzdecke',
					name: 'Scraping cycle of Schmutzdecke',
					unit: 'd',
					range: [10, 20],
					step: 1,
					minRange: 5
				}
			]
		}
	];
</script>

<OptimizationPage
	title="Biosand Filtration Optimization"
	wiki={wiki.method('biosand-filtration')}
	boundsPath="bsf_bounds/"
	optimizePath="opt_bsf/"
	{groups}
	note="Additionally any pathogens present in the water should have been reduced by at least 90 %."
/>
