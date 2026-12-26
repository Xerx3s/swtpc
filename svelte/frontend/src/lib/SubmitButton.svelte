<script lang="ts">
	import Button from '@smui/button';

	let { label, ...rest }: { label: string; onclick?: () => void; href?: string } = $props();
</script>

<div>
	<Button variant="unelevated" style="width: 50%" {...rest}>{label}</Button>
</div>

<style>
	div {
		display: flex;
		justify-content: center;
		margin-bottom: 1em;
	}
</style>
