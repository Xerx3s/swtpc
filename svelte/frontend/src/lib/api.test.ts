import { expect, it } from 'vitest';
import { describeError } from './api.ts';

it('names the wrong inputs', () => {
	expect(describeError(400, { initial_pH: ['A valid number is required.'] })).toBe(
		'Please check your inputs. initial pH: A valid number is required.'
	);
});
it('passes on the reason of the server', () => {
	expect(describeError(503, { detail: 'No weather.' })).toBe('No weather.');
});
it('has a text for everything else', () => {
	expect(describeError(500, null)).toContain('500');
});
