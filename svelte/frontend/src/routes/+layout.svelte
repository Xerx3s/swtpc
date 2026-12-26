<script lang="ts">
	import '@fontsource/roboto/300.css';
	import '@fontsource/roboto/400.css';
	import '@fontsource/roboto/500.css';
	import '@fontsource/roboto/700.css';
	import '@fontsource/roboto-mono/400.css';
	import 'material-icons/iconfont/filled.css';
	import type { Snippet } from 'svelte';
	import { goto } from '$app/navigation';
	import Button from '@smui/button';
	import IconButton, { Icon } from '@smui/icon-button';
	import List, { Item, Text } from '@smui/list';
	import Menu from '@smui/menu';
	import Switch from '@smui/switch';
	import TopAppBar, { Row, Section, Title } from '@smui/top-app-bar';
	import MethodsRow from '#lib/MethodsRow.svelte';
	import { app } from '#lib/state.svelte.ts';
	import { wiki } from '#lib/wiki.ts';

	let { children }: { children: Snippet } = $props();

	const PAGES = [
		['Home', '/'],
		['Analysis', '/analysis'],
		['Methods', '/methods']
	] as const;

	let menu: Menu;
</script>

<svelte:head><title>SWTPC – Sustainable Water Treatment</title></svelte:head>

<header>
	<Menu bind:this={menu}>
		<List>
			{#each PAGES as [name, path] (path)}
				<Item onSMUIAction={() => goto(path)}><Text>{name}</Text></Item>
			{/each}
			<Item onSMUIAction={() => window.open(wiki.home, '_blank', 'noreferrer')}>
				<Text>Knowledge Base</Text>
			</Item>
		</List>
	</Menu>

	<TopAppBar variant="static">
		<Row>
			<Section>
				<IconButton onclick={() => menu.setOpen(true)} aria-label="Menu">
					<Icon class="material-icons">menu</Icon>
				</IconButton>
				<Title><Button color="secondary" href="/">SWTPC</Button></Title>
			</Section>
			<Section align="end" toolbar>
				{app.advanced ? 'Advanced View' : 'Simple View'}
				<Switch
					color="secondary"
					bind:checked={app.advanced}
					icons={false}
					aria-label="Advanced View"
				/>
			</Section>
		</Row>
	</TopAppBar>

	{#if app.treatments}
		<MethodsRow treatments={app.treatments} />
	{/if}
</header>

<main>{@render children()}</main>

<style>
	header {
		margin-bottom: 1em;
	}
</style>
