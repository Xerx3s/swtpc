<script lang="ts">
	import Slider from '@smui/slider';

	let { value = $bindable() }: { value: number } = $props();

	const LEVELS = ['none', 'low', 'medium', 'high'];
</script>

<Slider bind:value min={0} max={3} step={1} input$aria-label="Turbidity" />
<div style="text-align: center">{LEVELS[value]}</div>
