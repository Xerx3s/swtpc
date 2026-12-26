<!-- Shows a progress bar, then the result or the reason why there is none. -->
<script lang="ts" generics="T">
	import type { Snippet } from 'svelte';
	import LinearProgress from '@smui/linear-progress';
	import { ApiError } from '#lib/api.ts';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';

	interface Props {
		title: string;
		/** Nothing is shown until there is a request. */
		request: Promise<T> | null;
		children: Snippet<[T]>;
	}
	let { title, request, children }: Props = $props();

	let element = $state<HTMLElement>();

	$effect(() => {
		const scroll = () => element?.scrollIntoView({ behavior: 'smooth' });
		scroll();
		request?.then(scroll, scroll);
	});
</script>

{#if request}
	<div bind:this={element} aria-live="polite">
		<Panels>
			<Panel {title}>
				{#await request}
					<LinearProgress indeterminate aria-label="Calculating" />
				{:then result}
					{@render children(result)}
				{:catch error}
					<p role="alert">
						{error instanceof ApiError ? error.message : 'An unexpected error occurred.'}
					</p>
				{/await}
			</Panel>
		</Panels>
	</div>
{/if}
