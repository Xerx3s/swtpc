/** Selects the treatment methods that fit the problems of the raw water. */

import { wiki } from '#lib/wiki.ts';

export type MethodId = 'flocculation' | 'bsf' | 'aaa' | 'sodis' | 'ro';

export interface Treatment {
	id: MethodId;
	name: string;
	shortName: string;
	/** Position in the treatment chain. */
	order: number;
	wiki: string;
	/** Page with the prediction model, if there is one. */
	page?: string;
}

export interface Problem {
	name: string;
	wiki: string;
}

export interface Analysis {
	problems: Problem[];
	treatments: Treatment[];
}

export interface SimpleInput {
	/** 0 none, 1 low, 2 medium, 3 high */
	turbidity: number;
	organicMaterial: boolean;
	salts: boolean;
	nitrate: boolean;
	coliforms: boolean;
	arsenic: boolean;
	fluoride: boolean;
}

export interface AdvancedInput {
	turbidity: number;
	ph: number;
	ec: number;
	tds: number;
	nitrate: number;
	arsenic: number;
	fluoride: number;
	tvc: number;
	coliforms: number;
	ecoli: number;
}

/** Highest value that needs no treatment. Units as in the input form. */
export const LIMITS = {
	turbidity: 5,
	tds: 600,
	nitrate: 50,
	arsenic: 0.01,
	fluoride: 1.5,
	tvc: 0,
	coliforms: 0,
	ecoli: 0
};

/** From this turbidity on, biosand filtration needs a flocculation before it. */
const FLOCCULATION_TURBIDITY = 10 * LIMITS.turbidity;

function treatment(id: MethodId, arsenic = false): Treatment {
	switch (id) {
		case 'flocculation':
			return {
				id,
				name: 'Flocculation',
				shortName: 'Flocc',
				order: 1,
				wiki: wiki.method('flocculation'),
				page: '/methods/flocculation/predict'
			};
		case 'ro':
			return {
				id,
				name: 'Reverse Osmosis',
				shortName: 'RO',
				order: 2,
				wiki: wiki.method('reverse-osmosis')
			};
		case 'bsf':
			return {
				id,
				name: arsenic ? 'modified Biosand Filtration' : 'Biosand Filtration',
				shortName: 'BSF',
				order: 2,
				wiki: wiki.method(`biosand-filtration${arsenic ? '#arsenic-removal' : ''}`),
				page: '/methods/bsf/predict'
			};
		case 'aaa':
			return {
				id,
				name: 'Activated Alumina Adsorption',
				shortName: 'AAA',
				order: 3,
				wiki: wiki.method('aaa'),
				page: '/methods/aaa/predict'
			};
		case 'sodis':
			return {
				id,
				name: 'SODIS',
				shortName: 'SODIS',
				order: 4,
				wiki: wiki.method('sodis'),
				page: '/methods/sodis/predict'
			};
	}
}

/** Keeps the entries whose condition is true. */
function selected<T>(entries: [boolean, T][]): T[] {
	return entries.filter(([condition]) => condition).map(([, entry]) => entry);
}

function problem(name: string, page: string): Problem {
	return { name, wiki: wiki.contaminant(page) };
}

export function analyzeSimple(water: SimpleInput): Analysis {
	const problems = selected([
		[water.turbidity > 0, problem('Turbidity', 'turbidity')],
		[water.organicMaterial, problem('Organic Material', 'organic-material')],
		[water.salts, problem('Salinity', 'salinity')],
		[water.nitrate, problem('Nitrate', 'nitrate')],
		[water.coliforms, problem('Pathogens', 'coliform-bacteria')],
		[water.arsenic, problem('Arsenic', 'arsenic')],
		[water.fluoride, problem('Fluoride', 'fluoride')]
	]);
	if (water.salts) {
		// Reverse osmosis also removes everything that is dissolved.
		return {
			problems,
			treatments: selected([
				[water.turbidity > 0, treatment('flocculation')],
				[true, treatment('ro')]
			])
		};
	}
	const lowOrMediumTurbidity = water.turbidity === 1 || water.turbidity === 2;
	return {
		problems,
		treatments: selected([
			[water.turbidity > 1, treatment('flocculation')],
			[
				lowOrMediumTurbidity || water.organicMaterial || water.nitrate || water.arsenic,
				treatment('bsf', water.arsenic)
			],
			[water.fluoride, treatment('aaa')],
			[water.coliforms, treatment('sodis')]
		])
	};
}

export function analyzeAdvanced(water: AdvancedInput): Analysis {
	const tooHigh = (name: keyof typeof LIMITS) => water[name] > LIMITS[name];
	const pathogens = tooHigh('tvc') || tooHigh('coliforms') || tooHigh('ecoli');
	const salts = tooHigh('tds');
	return {
		problems: selected([
			[tooHigh('turbidity'), problem('Turbidity', 'turbidity')],
			[tooHigh('nitrate'), problem('Nitrate', 'nitrate')],
			[salts, problem('Salinity', 'salinity')],
			[tooHigh('arsenic'), problem('Arsenic', 'arsenic')],
			[tooHigh('fluoride'), problem('Fluoride', 'fluoride')],
			[pathogens, problem('Pathogens', 'coliform-bacteria')]
		]),
		treatments: selected([
			[water.turbidity > FLOCCULATION_TURBIDITY, treatment('flocculation')],
			[salts, treatment('ro')],
			[
				!salts && (tooHigh('turbidity') || tooHigh('nitrate') || tooHigh('arsenic')),
				treatment('bsf', tooHigh('arsenic'))
			],
			[!salts && tooHigh('fluoride'), treatment('aaa')],
			[!salts && pathogens, treatment('sodis')]
		])
	};
}
