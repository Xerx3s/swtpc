type Range = [min: number, max: number];

/** Removes the rounding errors of calculations like 3 * 0.1. */
function clean(value: number): number {
	return Number(value.toFixed(6));
}

/** Widens a range until both ends are multiples of the step, as the slider requires. */
export function alignToStep([min, max]: Range, step: number): Range {
	return [clean(Math.floor(clean(min / step)) * step), clean(Math.ceil(clean(max / step)) * step)];
}

/** Limits and start values of a slider for the known data. */
export function sliderRanges(
	known: Range,
	preset: Range,
	step: number,
	minRange: number
): { limits: Range; selected: Range } {
	const [low, highest] = alignToStep(known, step);
	// Also with a single known value there must be room for both ends of the slider.
	const high = Math.max(highest, alignToStep([low, low + minRange], step)[1]);
	const end = Math.min(Math.max(preset[1], low + minRange), high);
	const start = Math.max(Math.min(preset[0], end - minRange), low);
	return { limits: [low, high], selected: alignToStep([start, end], step) };
}
