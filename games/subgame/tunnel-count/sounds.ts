// Songs and sounds are computed by sound/make.py and packed by sound/pack.sh. What each one is for stands in art-tool/sound/briefs/tunnel-count.json.
export const SONGS: Record<string, string> = Object.fromEntries(['line0', 'line1', 'line2', 'line3', 'line4', 'line4a', 'line4b', 'line5'].map((n) => [n, `bgm/${n}.mp3`]));
export const SOUNDS: Record<string, string> = Object.fromEntries(['knock0', 'knock1', 'knock2', 'knock3', 'knock4', 'echo', 'hum', 'hums', 'stir', 'huh', 'yawn', 'drop', 'in', 'out', 'arrive', 'star0', 'star1', 'star2', 'ticket', 'buy', 'tap', 'bell', 'roll', 'rain', 'wind', 'wheels', 'mill', 'clocks', 'frog0', 'frog1', 'frog2'].map((n) => [n, `sfx/${n}.wav`]));
/** Beats in one round of each line's tune. */
export const ROUND = [64, 64, 64, 48, 64, 64];
/** The song of a line at a speed: only the snow line has more than one. */
export const songOf = (line: number, bpm: number): string => 'line' + line + (line === 4 && bpm === 116 ? 'a' : line === 4 && bpm === 130 ? 'b' : '');
