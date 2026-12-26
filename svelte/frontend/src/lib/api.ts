const API_URL = import.meta.env.VITE_API_URL ?? 'https://api.sustainable-water.de';

/** Has a message that can be shown to the user. */
export class ApiError extends Error {}

export type Bounds = Record<string, [number, number]>;

export interface SodisForecast {
	message: string;
	duration: number;
	result: Record<
		'actual Radiation' | 'total Clouds' | 'Air Temp' | 'Water Temp' | 'Log Dis',
		number[]
	> & { time: string[] };
}

/** Turns the answer of the API to wrong inputs into a sentence. */
export function describeError(status: number, body: unknown): string {
	if (body && typeof body === 'object') {
		if ('detail' in body) return String(body.detail);
		if (status === 400) {
			const fields = Object.entries(body).map(
				([field, messages]) => `${field.replaceAll('_', ' ')}: ${[messages].flat().join(' ')}`
			);
			return `Please check your inputs. ${fields.join(' ')}`;
		}
	}
	return `The server could not answer the request (error ${status}).`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
	let response: Response;
	try {
		response = await fetch(`${API_URL}/${path}`, init);
	} catch {
		throw new ApiError('The server cannot be reached. Please try again later.');
	}
	const body = await response.json().catch(() => null);
	if (!response.ok) throw new ApiError(describeError(response.status, body));
	return body as T;
}

export const get = <T>(path: string) => request<T>(path);

export const post = <T>(path: string, data: unknown) =>
	request<T>(path, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(data)
	});

export async function getFlocculants(): Promise<string[]> {
	return (await get<[string, string][]>('floc/')).map(([name]) => name);
}
