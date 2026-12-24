// One Thing Apart, how a parade sounds. Every musician plays one bar of four beats, and each thing about him rules one thing in it:
// the instrument who plays the tune, the coat the chord, the hat the rhythm, the pet the last word of the bar.
// Two neighbours differ by one thing, so from bar to bar exactly one thing changes.

import type { Ctx } from '../../../engine/api/core';
import type { Man } from './rules';

/** Length of a beat in seconds. */
export const BEAT = 0.34;
export const BAR = BEAT * 4;
/** Semitones over C of the four steps of each chord: home, away, wanting home. */
const CHORDS = [[0, 4, 7, 12], [0, 5, 9, 12], [-1, 2, 7, 11]], ROOTS = [0, 5, 7];
/** When the notes of a bar begin, in beats: even steps, a skipping step, a rocking one. */
const RHYTHMS = [[0, 1, 2, 3], [0, 0.75, 1, 1.75, 2, 2.75, 3], [0, 0.667, 1, 1.667, 2, 2.667, 3]];
/** One phrase of eight steps for every street, the last for parades of one's own. */
const PHRASES = ['02312010', '01230231', '30212302', '21013210', '03230120', '12321031', '32013201', '02130213'].map((p) => [...p].map(Number));
const TOOL = ['n-drum', 'n-flute', 'n-squeeze'], LOUD = [0.62, 0.5, 0.4], PET = ['n-dog', 'n-bird', 'n-cat'];

/** One sound of a bar: when, in seconds from its beginning. */
export interface Note { at: number; name: string; rate: number; volume: number }
export function bar(m: Man, place: number, street: number, key: number): Note[] {
  const [hat, coat, tool, pet] = m.look, chord = CHORDS[coat], phrase = PHRASES[street % PHRASES.length], up = (n: number): number => 2 ** ((n + key) / 12), out: Note[] = [];
  RHYTHMS[hat].forEach((beat, i) => out.push({ at: beat * BEAT, name: TOOL[tool], rate: up(chord[phrase[(place * 4 + i) % 8]]), volume: LOUD[tool] * (beat % 1 ? 0.8 : 1) }));
  const root = ROOTS[coat] > 6 ? ROOTS[coat] - 12 : ROOTS[coat];
  out.push({ at: 0, name: 'n-bass', rate: up(root), volume: 0.6 }, { at: 2 * BEAT, name: 'n-bass', rate: up(root + (coat === 1 ? -5 : 7)), volume: 0.5 });
  for (const b of [1, 3]) out.push({ at: b * BEAT, name: 'n-snare', rate: 1, volume: tool === 0 ? 0.42 : 0.24 });
  // The pet comes in on the last half beat; the bird needs none of the tune's room.
  out.push({ at: 3.5 * BEAT, name: PET[pet], rate: pet === 1 ? up(chord[3] - 12) : up(root), volume: [0.55, 0.3, 0.34][pet] });
  return out;
}
export const keyOf = (n: number): number => [0, 2, -2, 3, -3, 1, 4][n % 7];
/** Plays a bar by the clock of the scene; call it every frame with the time since the bar began. */
export class Player {
  private left: Note[] = [];
  private ctx: Ctx;
  constructor(ctx: Ctx) { this.ctx = ctx; }
  start(notes: Note[]): void { this.left = notes.slice().sort((a, b) => a.at - b.at); }
  /** Returns the notes that began now. */
  tick(t: number): Note[] { const now: Note[] = []; while (this.left.length && this.left[0].at <= t) { const n = this.left.shift()!; this.ctx.audio.play(n.name, { rate: n.rate, volume: n.volume }); now.push(n); } return now; }
}
