<script lang="ts">
	import { post } from '#lib/api.ts';
	import ExternalLink from '#lib/ExternalLink.svelte';
	import Field from '#lib/Field.svelte';
	import FlocculantSelect from '#lib/FlocculantSelect.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import Results from '#lib/Results.svelte';
	import ResultTable from '#lib/ResultTable.svelte';
	import SubmitButton from '#lib/SubmitButton.svelte';
	import { wiki } from '#lib/wiki.ts';

	/** WHO guideline value in NTU */
	const TURBIDITY_LIMIT = 5;

	let inputs = $state({
		initial_pH: 8.2,
		initial_EC: 450,
		initial_turbidity: 130,
		flocculant: 'Moringa',
		floc_concentration: 20,
		floc_saline_Molarity: 0.3,
		floc_dose: 200,
		floc_cactus_share: 0,
		stirring_speed_coagulation_phase: 100,
		duration_coagulation_phase: 1,
		stirring_speed_flocculation_phase: 20,
		duration_flocculation_phase: 15,
		duration_sedimentation_phase: 45
	});
	let request = $state.raw<Promise<{ turbidity: string; ec: string }> | null>(null);

	async function predict() {
		if (inputs.flocculant === 'Kaktus') inputs.floc_cactus_share = 100;
		else if (inputs.flocculant === 'Moringa') inputs.floc_cactus_share = 0;

		const [tur, ec] = await Promise.all([
			post<{ final_turbidity: number }>('tur/', inputs),
			post<{ final_EC: number }>('ec/', inputs)
		]);
		return { turbidity: tur.final_turbidity.toFixed(0), ec: ec.final_EC.toFixed(0) };
	}
</script>

<Panels>
	<Panel title="Indicator Parameter">
		<Field
			bind:value={inputs.initial_pH}
			label="Initial pH"
			step={0.1}
			help="Initial pH of the raw water used"
		/>
		<Field
			bind:value={inputs.initial_EC}
			label="Initial EC"
			unit="µS/cm"
			step={1}
			help="Initial electrical conductivity of the raw water used"
		/>
		<Field
			bind:value={inputs.initial_turbidity}
			label="Initial Turbidity"
			unit="NTU"
			step={1}
			help="Initial turbidity of the raw water used"
		/>
	</Panel>
	<Panel title="Flocculant Parameter">
		<FlocculantSelect bind:value={inputs.flocculant} />
		<Field
			bind:value={inputs.floc_concentration}
			label="Flocculant Concentration in Base Solution"
			unit="g/l"
			step={1}
			help="Enter the amount of flocculant (usually powder form) that you wish to use to prepare the concentrated base solution."
		/>
		<Field
			bind:value={inputs.floc_saline_Molarity}
			label="Saline Molarity of Flocculant Base Solution"
			unit="mol/l"
			step={0.1}
			help="Enter the amount of salt you want to use to prepare the stock solution. Common salt (NaCl) has a molar mass of about 58 g/mol."
		/>
		{#if inputs.flocculant === 'MoringaKaktus'}
			<Field
				bind:value={inputs.floc_cactus_share}
				label="Cactus Share in Flocculant Base Solution"
				unit="%"
				step={1}
				help="Enter the percentage of cactus in the flocculant"
			/>
		{/if}
		<Field
			bind:value={inputs.floc_dose}
			label="Flocculant Dosage"
			unit="mg/l"
			step={1}
			help="Enter the amount of flocculant you want to use to flocculate one liter of raw water"
		/>
	</Panel>
	<Panel title="Flocculation Process Parameter">
		<Field
			bind:value={inputs.stirring_speed_coagulation_phase}
			label="Stirring Speed during Coagulation Phase"
			unit="RPM"
			step={1}
			help="Specify the stirring speed at the beginning of the flocculation process. This should be quite high during the coagulation phase."
		/>
		<Field
			bind:value={inputs.duration_coagulation_phase}
			label="Duration of Coagulation Phase"
			unit="min"
			step={1}
			help="Specify the stirring time at the beginning of the flocculation process. This should be quite short during the coagulation phase. Normally a stirring time around a minute or two should be enough."
		/>
		<Field
			bind:value={inputs.stirring_speed_flocculation_phase}
			label="Stirring Speed during Flocculation Phase"
			unit="RPM"
			step={1}
			help="Specify the stirring speed during the flocculation phase of the process. This should not be too high."
		/>
		<Field
			bind:value={inputs.duration_flocculation_phase}
			label="Duration of Flocculation Phase"
			unit="min"
			step={1}
			help="Specify the stirring time during the flocculation phase of the process. This shouldn't be too short. Wait until visibly larger flocs have formed before proceeding to the next phase."
		/>
		<Field
			bind:value={inputs.duration_sedimentation_phase}
			label="Duration of Sedimentation Phase"
			unit="min"
			step={1}
			help="Specify the sedimentation time at the end of the flocculation process. This should be quite long. Wait until all the flocs have settled. Longer standing times rarely have negative effects."
		/>
	</Panel>
</Panels>

<SubmitButton label="Predict" onclick={() => (request = predict())} />

<Results title="Prediction" {request}>
	{#snippet children(result)}
		<div>
			Based on the values entered above, an EC of {result.ec} µS/cm should result. The residual turbidity
			is approximately {result.turbidity} NTU.
		</div>
		{#if Number(result.turbidity) > TURBIDITY_LIMIT}
			<div>
				Since the residual turbidity is still above the WHO guideline value of {TURBIDITY_LIMIT} NTU,
				it is recommended to integrate another treatment stage for turbidity reduction. For example,
				<ExternalLink href={wiki.method('biosand-filtration')}>biosand filtration</ExternalLink> can be
				useful for this.
			</div>
		{/if}
		<ResultTable
			rows={[
				['Final EC (in µS/cm)', result.ec],
				['Final turbidity (in NTU)', result.turbidity]
			]}
		/>
	{/snippet}
</Results>
