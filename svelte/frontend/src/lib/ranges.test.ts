import { expect, it } from 'vitest';
import { alignToStep, sliderRanges } from './ranges.ts';

it.each([
	[[7.03, 8.97], 0.1, [7, 9]],
	[[5.3, 59.6], 0.5, [5, 60]],
	[[0.1, 0.3], 0.1, [0.1, 0.3]],
	[[72, 131], 5, [70, 135]]
] as [[number, number], number, [number, number]][])('aligns %j to %d', (range, step, expected) => {
	expect(alignToStep(range, step)).toEqual(expected);
});
it('keeps the preset where possible', () => {
	expect(sliderRanges([7.03, 8.97], [8, 9], 0.1, 0.2)).toEqual({
		limits: [7, 9],
		selected: [8, 9]
	});
});
it('moves the preset into the known data', () => {
	expect(sliderRanges([20, 50], [10, 60], 1, 5).selected).toEqual([20, 50]);
	expect(sliderRanges([20, 50], [5, 10], 1, 5).selected).toEqual([20, 25]);
	expect(sliderRanges([20, 50], [60, 70], 1, 5).selected).toEqual([45, 50]);
});
it('works if only one value is known', () => {
	expect(sliderRanges([15, 15], [10, 15], 1, 1)).toEqual({ limits: [15, 16], selected: [15, 16] });
});
