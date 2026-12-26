<script lang="ts">
	import OptimizationPage, { type ParameterGroup } from '#lib/OptimizationPage.svelte';
	import { wiki } from '#lib/wiki.ts';

	const groups: ParameterGroup[] = [
		{
			name: 'Indicator Parameter',
			parameters: [
				{
					id: 'initial_pH',
					name: 'Initial pH-Value',
					unit: '',
					range: [8, 9],
					step: 0.1,
					minRange: 0.2,
					digits: 1
				},
				{
					id: 'initial_EC',
					name: 'Initial EC',
					unit: 'µS/cm',
					range: [400, 600],
					step: 1,
					minRange: 1
				},
				{
					id: 'initial_turbidity',
					name: 'Initial Turbidity',
					unit: 'NTU',
					range: [80, 120],
					step: 1,
					minRange: 10
				}
			]
		},
		{
			name: 'Flocculant Parameter',
			parameters: [
				{
					id: 'floc_concentration',
					name: 'Flocculant Concentration in Base Solution',
					unit: 'g/l',
					range: [20, 30],
					step: 1,
					minRange: 1
				},
				{
					id: 'floc_saline_Molarity',
					name: 'Saline Molarity of Flocculant Base Solution',
					unit: 'mol/l',
					range: [0.1, 0.5],
					step: 0.1,
					minRange: 0.1,
					digits: 1
				},
				{
					id: 'floc_cactus_share',
					name: 'Cactus Share in Flocculant Base Solution',
					unit: '%',
					range: [0, 100],
					step: 1,
					minRange: 5
				},
				{
					id: 'floc_dose',
					name: 'Flocculant Dosage',
					unit: 'mg/l',
					range: [100, 300],
					step: 1,
					minRange: 25
				}
			]
		},
		{
			name: 'Flocculation Process Parameter',
			parameters: [
				{
					id: 'stirring_speed_coagulation_phase',
					name: 'Stirring Speed during Coagulation Phase',
					unit: 'RPM',
					range: [75, 125],
					step: 5,
					minRange: 5
				},
				{
					id: 'duration_coagulation_phase',
					name: 'Duration of Coagulation Phase',
					unit: 'minutes',
					range: [1, 2],
					step: 1,
					minRange: 1
				},
				{
					id: 'stirring_speed_flocculation_phase',
					name: 'Stirring Speed during Flocculation Phase',
					unit: 'RPM',
					range: [20, 30],
					step: 5,
					minRange: 5
				},
				{
					id: 'duration_flocculation_phase',
					name: 'Duration of Flocculation Phase',
					unit: 'minutes',
					range: [10, 15],
					step: 1,
					minRange: 1
				},
				{
					id: 'duration_sedimentation_phase',
					name: 'Duration of Sedimentation Phase',
					unit: 'minutes',
					range: [30, 60],
					step: 1,
					minRange: 5
				}
			]
		}
	];
</script>

<OptimizationPage
	title="Flocculation Optimization"
	wiki={wiki.method('flocculation')}
	boundsPath="floc_bounds/"
	optimizePath="opt_tur/"
	extra={{ pred_type: 'tur', flocculant: 'Moringa' }}
	{groups}
/>
