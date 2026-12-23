// The songs, and the rows of arrows of one dance. maps.ts is written by sound/maps.mjs from what the composer delivered.
import { dice, type Dir, type Row } from './judge';
import { MAPS } from './maps';

export interface Section { bar: number; bars: number; name: string; energy: number; feel: string }
export interface SongMap { bpm: number; bars: number; seconds: number; /** Bar on whose first beat the last hit falls. */ last: number; sections: Section[] }
export interface Song { id: string; name: { ja: string; zh: string; en: string }; mood: { ja: string; zh: string; en: string } }

const ALL: Song[] = [
  { id: 'skyline', name: { ja: 'スカイライン', zh: '天际线', en: 'Skyline' }, mood: { ja: '屋上に、ひとり。街が目をさます', zh: '一个人站上天台，城市一点点亮起来', en: 'Alone on the roof, and the city wakes' } },
];
export const SONGS = ALL.filter((s) => MAPS[s.id]);
export const mapOf = (song: Song): SongMap => MAPS[song.id];
export const sectionAt = (map: SongMap, bar: number): Section => map.sections.filter((s) => s.bar <= bar).pop() ?? map.sections[0];

/** The beat of the bar on which the player strikes, counted from 0. */
export const STRIKE = 3;
/** Arrows of a row: from the quietest to the loudest part of the song. */
const LENGTHS = [[2, 2, 3, 3, 4], [3, 4, 4, 5, 6], [5, 6, 6, 7, 8]];

/** One row a bar, from the third bar on; the last row ends on the last hit of the song. */
export function rowsOf(song: Song, level: number, seed: number): Row[] {
  const map = mapOf(song), beat = 60 / map.bpm, roll = dice(seed * 7919 + level * 131 + 5), rows: Row[] = [];
  let before: Dir[] = [];
  for (let bar = 2; bar < map.last; bar++) {
    const final = bar === map.last - 1, { energy } = sectionAt(map, bar), warm = bar < 4 ? 1 : 0, want = Math.max(2, LENGTHS[level][Math.max(0, Math.min(4, energy - 1))] - warm);
    let keys: Dir[] = [];
    // Phrases come back once, so that one can learn them: every second row of a pair often repeats the first with a new end.
    if (bar % 2 && before.length >= want && roll() < 0.45) keys = before.slice(0, want - 1);
    while (keys.length < want) {
      const d = Math.floor(roll() * 4) as Dir, n = keys.length;
      if (n > 1 && keys[n - 1] === d && keys[n - 2] === d) continue;
      if (level === 0 && n && Math.abs(keys[n - 1] - d) === 3 && roll() < 0.5) continue;
      keys.push(d);
    }
    before = keys;
    rows.push({ keys, bar, t: (final ? map.last * 4 : bar * 4 + STRIKE) * beat });
  }
  return rows;
}
