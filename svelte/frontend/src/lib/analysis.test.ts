import { describe, expect, it } from 'vitest';
import { analyzeAdvanced, analyzeSimple, type Analysis } from './analysis.ts';

const simple = {
	turbidity: 0,
	organicMaterial: false,
	salts: false,
	nitrate: false,
	coliforms: false,
	arsenic: false,
	fluoride: false
};
const advanced = {
	turbidity: 4,
	ph: 7.5,
	ec: 400,
	tds: 200,
	nitrate: 0,
	arsenic: 0,
	fluoride: 0,
	tvc: 0,
	coliforms: 0,
	ecoli: 0
};
const ids = (analysis: Analysis) => analysis.treatments.map((t) => t.id);

describe('simple analysis', () => {
	it('needs no treatment for clean water', () => {
		expect(analyzeSimple(simple)).toEqual({ problems: [], treatments: [] });
	});
	it.each([
		[1, ['bsf']],
		[2, ['flocculation', 'bsf']],
		[3, ['flocculation']]
	])('turbidity %i', (turbidity, expected) => {
		expect(ids(analyzeSimple({ ...simple, turbidity }))).toEqual(expected);
	});
	it('uses reverse osmosis for salty water', () => {
		expect(ids(analyzeSimple({ ...simple, salts: true, turbidity: 1, coliforms: true }))).toEqual([
			'flocculation',
			'ro'
		]);
	});
	it('uses the modified filter against arsenic', () => {
		const [filter] = analyzeSimple({ ...simple, arsenic: true }).treatments;
		expect(filter.name).toBe('modified Biosand Filtration');
		expect(filter.wiki).toContain('#arsenic-removal');
	});
});

describe('advanced analysis', () => {
	it('needs no treatment within the limits', () => {
		expect(ids(analyzeAdvanced(advanced))).toEqual([]);
	});
	it('selects the steps in the right order', () => {
		const water = { ...advanced, turbidity: 80, fluoride: 2, ecoli: 1 };
		expect(ids(analyzeAdvanced(water))).toEqual(['flocculation', 'bsf', 'aaa', 'sodis']);
	});
	it('uses the normal filter while arsenic is below the limit', () => {
		const [filter] = analyzeAdvanced({ ...advanced, nitrate: 60, arsenic: 0.005 }).treatments;
		expect(filter.name).toBe('Biosand Filtration');
	});
	it('uses reverse osmosis for salty water', () => {
		expect(ids(analyzeAdvanced({ ...advanced, tds: 700, tvc: 10 }))).toEqual(['ro']);
	});
});
