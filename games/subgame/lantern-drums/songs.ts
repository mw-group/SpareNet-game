// The songs and how a part written by the composer becomes the lanterns of one difficulty.
// parts.ts is written by sound/parts.mjs from what the composer delivered with each song.
import type { Chart, Hand } from './judge';
import { PARTS } from './parts';

/** A part as delivered: beats count from the first sample of the song. */
export interface Part {
  bpm: number; beatsPerBar: number; bars: number; seconds: number;
  notes: [beat: number, hand: Hand | 'B', rank: number][];
  rolls: [beat: number, beats: number, rank: number][];
}
export interface Song { id: string; name: { ja: string; zh: string; en: string }; mood: { ja: string; zh: string; en: string } }

export const SONGS: Song[] = [
  { id: 'firstlight', name: { ja: 'はじめの灯', zh: '第一盏灯', en: 'First Light' }, mood: { ja: '日が落ちて、最初のちょうちん', zh: '天刚黑，巷子里亮起第一盏灯', en: 'Dusk, and the first lantern goes up' } },
];

/** Level 0 to 2: the notes of rank 1, of 1 and 2, or all. */
export function chartOf(song: Song, level: number): Chart {
  const p = PARTS[song.id], beat = 60 / p.bpm, rolls = p.rolls.filter((r) => r[2] <= level + 1).map(([b, len]) => ({ t: b * beat, end: (b + len) * beat, hits: 0 }));
  // A roll takes the place of the lanterns the easier parts have there, and leaves a moment to come to rest.
  const notes = p.notes.filter((n) => n[2] <= level + 1).map(([b, hand]) => ({ t: b * beat, hand })).filter((n) => !rolls.some((r) => n.t > r.t - 0.12 && n.t < r.end + 0.22));
  return { notes, rolls };
}
export const partOf = (song: Song): Part => PARTS[song.id];
