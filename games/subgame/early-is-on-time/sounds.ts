// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/early-is-on-time.json.
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'page', 'buy', 'drum', 'drum.soft', 'step', 'hey', 'oops', 'light', 'flute', 'bell', 'choir', 'feet', 'win', 'lose', 'water', 'wind'].map((n) => [n, `sfx/${n}.wav`]));
