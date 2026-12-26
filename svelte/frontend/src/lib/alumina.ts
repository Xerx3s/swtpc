/** WHO guideline value for fluoride in mg/l. */
export const FLUORIDE_LIMIT = 1.5;

export interface AluminaDose {
	/** g per process */
	perProcess: number;
	/** g per day */
	perDay: number;
}

/**
 * Activated alumina that is needed to get the fluoride down to the limit.
 * @param concentration fluoride in the raw water in mg/l
 * @param coverage fluoride that one gram of alumina adsorbs, in mg/g
 * @param volume treated water per process in l
 * @param dailyWater water that is needed per day in l
 */
export function aluminaDose(
	concentration: number,
	coverage: number,
	volume: number,
	dailyWater: number
): AluminaDose {
	const fluorideToRemove = Math.max(concentration - FLUORIDE_LIMIT, 0) * volume; // mg
	const perProcess = fluorideToRemove / coverage;
	return { perProcess, perDay: (dailyWater / volume) * perProcess };
}
