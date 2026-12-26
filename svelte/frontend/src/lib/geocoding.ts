/** Place names and coordinates from OpenStreetMap. */

const NOMINATIM_URL = 'https://nominatim.openstreetmap.org';

export interface Place {
	city: string;
	country: string;
}
export interface Position {
	lat: number;
	lng: number;
}

async function nominatim<T>(path: string, params: Record<string, string>): Promise<T> {
	const query = new URLSearchParams({ format: 'jsonv2', ...params });
	const response = await fetch(`${NOMINATIM_URL}/${path}?${query}`);
	if (!response.ok) throw new Error(`Nominatim: ${response.status}`);
	return response.json();
}

/** City and country at a position; empty if unknown (for example at sea). */
export async function describePlace(lat: number, lng: number): Promise<Place> {
	try {
		const { address } = await nominatim<{ address?: Record<string, string> }>('reverse', {
			lat: String(lat),
			lon: String(lng)
		});
		return {
			city: address?.city ?? address?.town ?? address?.village ?? '',
			country: address?.country ?? ''
		};
	} catch {
		return { city: '', country: '' };
	}
}

/** All places with this name. */
export async function findPlaces({ city, country }: Place): Promise<Position[]> {
	const places = await nominatim<{ lat: string; lon: string }[]>('search', { city, country });
	return places.map(({ lat, lon }) => ({ lat: Number(lat), lng: Number(lon) }));
}
