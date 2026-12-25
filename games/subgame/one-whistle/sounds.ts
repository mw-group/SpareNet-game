// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/one-whistle.json.
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'page', 'together', 'apart', 'downL', 'downR', 'upL', 'upR', 'walk', 'baa0', 'baa1', 'baa2', 'send', 'gate', 'clap', 'pen', 'accordion', 'train', 'ribbon', 'meadow'].map((n) => [n, `sfx/${n}.wav`]));
