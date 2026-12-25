// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/pond-in-time.json.
export const SOUNDS: Record<string, string> = Object.fromEntries([...Array.from({ length: 12 }, (_, i) => 'v' + i), 'tap', 'no', 'page', 'up', 'down', 'lead', 'lamp', 'fly', 'buy', 'tub', 'hush', 'drop', 'good', 'nearly', 'end', 'night', 'hum', 'rain'].map((n) => [n, `sfx/${n}.wav`]));
