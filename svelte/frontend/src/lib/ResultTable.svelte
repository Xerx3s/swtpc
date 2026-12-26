<script lang="ts">
	import DataTable, { Body, Cell, Head, Row } from '@smui/data-table';

	let { rows }: { rows: [description: string, value: string | number][] } = $props();
</script>

<DataTable table$aria-label="Results" style="max-width: 100%">
	<Head>
		<Row>
			<Cell>Description</Cell>
			<Cell numeric>Value</Cell>
		</Row>
	</Head>
	<Body>
		{#each rows as [description, value] (description)}
			<Row>
				<Cell style="white-space: normal">{description}</Cell>
				<Cell numeric>{value}</Cell>
			</Row>
		{/each}
	</Body>
</DataTable>
