// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/not-the-warmest.json.
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'page', 'step', 'frost', 'search', 'took', 'light', 'match', 'kettle', 'boil', 'out', 'creak', 'turn', 'hug', 'shiver', 'buy', 'end', 'wind', 'fire'].map((n) => [n, `sfx/${n}.wav`]));
