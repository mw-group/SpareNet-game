// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/one-crab-home.json.
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'page', 'lift', 'put1', 'put2', 'put3', 'turn', 'claw', 'twice', 'undo', 'tide', 'roll', 'ebb', 'ready', 'paint', 'plop', 'drum', 'gull', 'step', 'knock', 'end', 'sea'].map((n) => [n, `sfx/${n}.wav`]));
