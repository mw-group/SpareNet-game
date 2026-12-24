// Songs and sounds are computed by sound/make.py and packed by sound/pack.sh. What each one is for stands in art-tool/sound/briefs/what-day-was-it.json.
export const SONGS: Record<string, string> = { square: 'bgm/square.mp3', room: 'bgm/room.mp3' };
export const SOUNDS: Record<string, string> = Object.fromEntries(['day0', 'day1', 'day2', 'day3', 'day4', 'day5', 'day6', 'flip', 'tear', 'drop', 'step', 'week', 'yes', 'hm', 'tap', 'come', 'thanks', 'paste', 'ring', 'learn', 'sign', 'end'].map((n) => [n, `sfx/${n}.wav`]));
