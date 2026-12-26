const WIKI_URL = 'https://wiki.sustainable-water.de';

export const wiki = {
	home: WIKI_URL,
	method: (name: string) => `${WIKI_URL}/en/methods/${name}`,
	contaminant: (name: string) => `${WIKI_URL}/en/contaminants/${name}`
};
