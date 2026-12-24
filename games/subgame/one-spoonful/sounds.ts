// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/one-spoonful.json.
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'dull', 'dip', 'lift', 'bean0', 'bean1', 'stir', 'scrape', 'pour', 'yes', 'no', 'stamp', 'buy', 'feast'].map((n) => [n, `sfx/${n}.wav`]));
