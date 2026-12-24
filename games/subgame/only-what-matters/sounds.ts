// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/only-what-matters.json.
export const SOUNDS: Record<string, string> = Object.fromEntries([...Array.from({ length: 8 }, (_, i) => 'n' + i), 'sour', 'cloth', 'huh', 'tea', 'door', 'tock', 'oops', 'cat', 'home', 'lost', 'room', 'tap'].map((n) => [n, `sfx/${n}.wav`]));
