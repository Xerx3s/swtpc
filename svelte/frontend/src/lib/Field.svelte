<!-- Input field with an optional explanation when the mouse is over it. -->
<script lang="ts">
	import Textfield from '@smui/textfield';
	import Tooltip, { Label, Wrapper } from '@smui/tooltip';

	interface Props {
		value: number | string | null;
		label: string;
		type?: 'number' | 'text';
		unit?: string;
		step?: number | 'any';
		min?: number;
		max?: number;
		help?: string;
	}
	let {
		value = $bindable(),
		label,
		type = 'number',
		unit,
		step = 'any',
		min,
		max,
		help
	}: Props = $props();

	const limits = $derived(
		type === 'number' ? { input$step: step, input$min: min, input$max: max } : {}
	);
</script>

{#if help}
	<Wrapper>
		<Textfield {type} bind:value {label} suffix={unit} style="width: 100%" {...limits} />
		<Tooltip><Label>{help}</Label></Tooltip>
	</Wrapper>
{:else}
	<Textfield {type} bind:value {label} suffix={unit} style="width: 100%" {...limits} />
{/if}
