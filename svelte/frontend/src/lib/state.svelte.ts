import type { Treatment } from '#lib/analysis.ts';

/** Settings and results that are kept while the user moves between the pages. */
export const app = $state({
	advanced: false,
	/** Treatment steps of the last analysis, shown below the navigation bar. */
	treatments: null as Treatment[] | null,
	location: {
		lat: 49.87334845778753,
		lng: 8.65687138520094,
		city: 'Darmstadt',
		country: 'Deutschland'
	}
});
