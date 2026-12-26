import { expect, it } from 'vitest';
import { aluminaDose } from './alumina.ts';

it('calculates the amount per process and per day', () => {
	const dose = aluminaDose(10, 5, 10, 20);
	expect(dose.perProcess).toBeCloseTo(17); // (10 - 1.5) mg/l * 10 l / 5 mg/g
	expect(dose.perDay).toBeCloseTo(34);
});
it('needs nothing below the limit', () => {
	expect(aluminaDose(1, 5, 10, 20)).toEqual({ perProcess: 0, perDay: 0 });
});
