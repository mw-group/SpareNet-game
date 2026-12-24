// A Tune for a Kite, the rules without any picture: songs, the flight of a kite on its string, and how well a line was flown.
// Heights are the eight steps of the tune, 1 the lowest and 8 the highest; anything between two steps is allowed.

export interface Note { from: number; to: number; units: number }
export type How = 'hum' | 'half' | 'back' | 'up' | 'known';
/** One line to fly. `options` are all the ways that count as right; the first is the one that is hummed. */
export interface Phrase { options: Note[][]; how: How; which: 'a' | 'b' }
export interface Song { id: string; season: number; speed: number; a: string; b: string; order: string; need: number }

export const SONGS: Song[] = ([
  ['slope', 0, 0.8, '1 2 3- 2-', '3 4 3- 1-', 'aababa'], ['quilt', 0, 1, '3- 5 4 3-', '2- 4 3 1-', 'ababba'], ['brook', 0, 1.1, '2 3 4 3 5--', '5 4 3 4 2--', 'abaabb'], ['school', 0, 1.3, '5 5 4 3 1~5-', '3 2 3 5 5~1-', 'aabbabab'],
  ['paddy', 1, 1.2, '1- 3- 2 1 4-', '4- 5- 3 2 1-', 'ababbaab'], ['frogs', 1, 1.6, '1 5 1 5 3 1', '6 2 6 2 4 1', 'aabbabab'], ['well', 1, 1.7, '6 4 2 1 3 5-', '2 4 6 7 5 3-', 'abababba'], ['peaks', 1, 1.9, '5 6 8- 6 5 3-', '3 5 6- 5 3 1-', 'abbaabab'],
  ['persimmon', 2, 1.6, '3 4 5 6 5 4 3-', '5 6 5 3 2 3 1-', 'ababbaab'], ['reel', 2, 2.2, '8 7 6 5 6 4 3-', '3 4 6 5 6 7 8-', 'abababab'], ['geese', 2, 2.2, '2 3 5 6 5 3 2-', '6 5 6 4 5 3 1-', 'ababbbaa'], ['steps', 2, 2.4, '1 2 3 2 3 4 3-', '2 3 4 3 4 5 4-', 'abababab'],
  ['snow', 3, 2.1, '6 5 6 5 3 5 3 2-', '2 3 2 3 5 6 5 3-', 'abbaabba'], ['pair', 3, 2.6, '3 5 6 5 3 2 3 5-', '1 2 3 2 1 3 2 1-', 'ababbaabab'], ['villages', 3, 2.7, '5 6 8 6 5 3 5 6 5-', '3 5 3 2 1 2 3 5 1-', 'ababbaabba'], ['thaw', 3, 2.9, '1 3 5 6 8 7 6 5 6-', '6 5 3 5 6 5 3 2 1-', 'abababbaab'],
] as [string, number, number, string, string, string][]).map(([id, season, speed, a, b, order], i) => ({ id: id, season: season, speed: speed, a: a, b: b, order: order, need: i ? Math.ceil(i * 1.35) : 0 }));

export const read = (s: string): Note[] => s.split(' ').map((w) => { const m = /^(\d)(?:~(\d))?(-*)$/.exec(w)!; return { from: +m[1], to: +(m[2] ?? m[1]), units: 1 + m[3].length }; });
export const unitsOf = (n: Note[]): number => n.reduce((a, v) => a + v.units, 0);
const moved = (n: Note[], by: number): Note[] => n.map((v) => ({ ...v, from: Math.max(1, Math.min(8, v.from + by)), to: Math.max(1, Math.min(8, v.to + by)) }));
/** Three ways home, learnt in the song of the persimmons: all the way down, a question, not wanting to leave. */
export const ENDINGS = [[2, 3, 1], [5, 6, 5], [2, 1, 2]];
const ended = (n: Note[]): Note[][] => ENDINGS.map((e) => n.map((v, i) => { const k = i - (n.length - 3); return k < 0 ? v : { from: e[k], to: e[k], units: v.units }; }));

/** All lines of a song in their order. */
export function phrases(i: number): Phrase[] {
  const s = SONGS[i], seen = { a: 0, b: 0 }, a = read(s.a), b = read(s.b);
  return [...s.order].map((c, k) => {
    const which = c as 'a' | 'b', n = ++seen[which]; let notes = which === 'a' ? a : b, how: How = 'hum';
    if (s.id === 'steps') { notes = moved(notes, Math.floor(k / 2)); if (k > 1) how = 'up'; }
    // From the third time on the second note is another one, so that nobody can only repeat.
    else if (n > 2 && s.id !== 'reel' && s.id !== 'thaw') { const by = n % 2 ? 1 : -1, v = notes[1]; if (v.from === v.to) { const to = v.from + by < 1 || v.from + by > 7 ? v.from - by : v.from + by; notes = notes.map((q, j) => (j === 1 ? { ...q, from: to, to: to } : q)); } }
    if (s.id === 'reel' && which === 'b') how = 'back';
    if (s.id === 'thaw') how = 'known';
    let options = [notes];
    if (which === 'b' && (s.id === 'persimmon' || (n < 3 && ['geese', 'snow', 'villages'].includes(s.id)))) { how = 'half'; options = [notes, ...ended(notes)]; }
    return { options: options, how: how, which: which };
  });
}
/** How many lines are hummed one after another before they are flown. */
export const groupOf = (i: number): number => (SONGS[i]?.id === 'well' ? 2 : 1);

/** Where the tune is at a moment, counted in units. */
export function heightAt(n: Note[], u: number): number { let at = 0; for (const v of n) { if (u < at + v.units) return v.from + (v.to - v.from) * Math.max(0, Math.min(1, (u - at) / v.units)); at += v.units; } return n[n.length - 1].to; }
export function noteAt(n: Note[], u: number): number { let at = 0; for (let i = 0; i < n.length; i++) { at += n[i].units; if (u < at) return i; } return n.length - 1; }

// ───────── the kite ─────────
export type KiteId = 'paper' | 'swallow' | 'carp' | 'dragonfly' | 'lantern' | 'centipede' | 'eagle' | 'moon';
export interface Kite { id: KiteId; cost: number; quick: number; calm: number; pull: number; high: number; ring: number; leap?: boolean }
/** quick: how fast it follows; calm: below 1 it swings past its goal; pull: how far a step reaches out to it; high: what the two highest steps cost. */
export const KITES: Kite[] = ([['paper', 0, 25, 0.9, 0.3, 30, 1], ['swallow', 60, 38, 0.62, 0.3, 30, 1], ['carp', 90, 19, 1.05, 0.4, 30, 1], ['dragonfly', 130, 25, 0.9, 0.45, 30, 1], ['lantern', 170, 24, 0.95, 0.3, 20, 1], ['centipede', 220, 24, 0.9, 0.3, 30, 1], ['eagle', 280, 27, 0.75, 0.3, 30, 1, true], ['moon', 350, 24, 0.95, 0.3, 30, 1.5]] as [KiteId, number, number, number, number, number, number, boolean?][]).map(([id, cost, quick, calm, pull, high, ring, leap]) => ({ id: id, cost: cost, quick: quick, calm: calm, pull: pull, high: high, ring: ring, leap: leap }));
export type TailId = 'ribbon' | 'rings' | 'whistle' | 'feather' | 'bell';
export const TAILS: { id: TailId; cost: number }[] = [{ id: 'ribbon', cost: 50 }, { id: 'rings', cost: 70 }, { id: 'whistle', cost: 100 }, { id: 'feather', cost: 130 }, { id: 'bell', cost: 160 }];

/** One kite in the air. The string has 100 of strength; pulling spends it, letting go brings it back. */
export class Flight {
  h = 3; v = 0; power = 100; private old = 0; constructor(readonly kite: Kite, readonly heavy: boolean, readonly tail: TailId | null = null) {}
  step(dt: number, hold: boolean, hand: number): void {
    const k = this.kite; let want = Math.max(0.6, Math.min(8.4, hand));
    if (hold) { this.power = Math.max(0, this.power - (this.h > 6.5 ? k.high : 14) * dt); if (this.power < 20) want = Math.min(want, 6.3); } else { this.power = Math.min(100, this.power + (this.tail === 'whistle' ? 60 : 40) * dt); want = this.h; }
    const near = Math.round(want); if (hold && Math.abs(want - near) < k.pull) want = near + (want - near) * 0.25;
    let quick = k.quick * (this.heavy ? 0.78 : 1); if (k.leap && Math.abs(want - this.old) > 2.5) quick *= 1.7;
    this.old += (want - this.old) * Math.min(1, dt * 8);
    for (let i = 0; i < 4; i++) { const q = dt / 4; this.v += ((want - this.h) * quick * quick - 2 * k.calm * quick * this.v) * q; this.h += this.v * q; }
    if (!hold) this.v *= 0.9;
  }
  /** While the wind hums the string rests, but only up to 80. */
  rest(dt: number): void { if (this.power < 80) this.power = Math.min(80, this.power + 40 * dt); }
}

/** Measures a line while it is flown: how much of its time lay within half a step of the tune. A kite that never moves closes nothing. */
export class Judge {
  good: number[]; time = 0; private top = 0; private bottom = 9;
  constructor(readonly options: Note[][], readonly speed: number, readonly low = 0) { this.good = options.map(() => 0); }
  target(o: number, t: number): number { return Math.max(1, heightAt(this.options[o], t * this.speed) - this.low); }
  /** `held` is false while the string is let go: then nothing is hummed. */
  add(t: number, dt: number, h: number, held: boolean): void { this.time += dt; if (!held) return; this.top = Math.max(this.top, h); this.bottom = Math.min(this.bottom, h); this.options.forEach((_, o) => { if (Math.min(...[t - 0.22, t - 0.11, t, t + 0.1].map((q) => Math.abs(h - this.target(o, Math.max(0, q))))) <= 0.5) this.good[o] += dt; }); }
  get share(): number { return this.time ? Math.max(...this.good) / this.time : 0; }
  get closed(): boolean { return this.share >= 0.7 && this.top - this.bottom > 0.9; }
}
export const starsOf = (closed: number, all: number): number => { const k = closed / all; return k >= 0.95 ? 3 : k >= 0.78 ? 2 : k >= 0.5 ? 1 : 0; };
/** Paper for a flight: two for a line, one for a ring, more for stars. */
export const paperFor = (closed: number, rings: number, stars: number, before: number): number => closed * 2 + Math.min(10, rings) + (stars ? 8 + stars * 6 : 0) + Math.max(0, stars - before) * 12;

// ───────── songs of one's own ─────────
/** Lines of six fields, each with a height. Equal neighbours are one long note. */
export interface Own { season: number; kite: number; speed: number; name: number; lines: number[][] }
export const SPEEDS = [1.1, 1.4, 1.7, 2, 2.3, 2.6, 2.8, 2.9];
const LETTERS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
export const notesOf = (l: number[]): Note[] => { const out: Note[] = []; for (const h of l) { const p = out[out.length - 1]; if (p && p.from === h) p.units++; else out.push({ from: h, to: h, units: 1 }); } return out; };
/** Two letters for the way it is flown, two for the name, four for every line, one that checks the rest. */
export function toCode(o: Own): string {
  let s = LETTERS[o.season * 8 + o.kite] + LETTERS[o.speed] + LETTERS[o.name >> 4] + LETTERS[o.name & 15];
  for (const l of o.lines) { let n = 0; for (const h of l) n = n * 8 + h - 1; s += LETTERS[(n >> 15) & 31] + LETTERS[(n >> 10) & 31] + LETTERS[(n >> 5) & 31] + LETTERS[n & 31]; }
  let c = 11; for (const q of s) c = (c * 29 + LETTERS.indexOf(q)) % 31; return s + LETTERS[c];
}
export function fromCode(text: string): Own | null {
  const s = [...text.toUpperCase()].filter((c) => LETTERS.includes(c)).join(''), v = [...s].map((c) => LETTERS.indexOf(c)), lines: number[][] = [];
  if (s.length < 9 || (s.length - 5) % 4 || s.length > 69) return null;
  for (let i = 4; i < s.length - 1; i += 4) { let n = (v[i] << 15) | (v[i + 1] << 10) | (v[i + 2] << 5) | v[i + 3]; const l: number[] = []; for (let k = 0; k < 6; k++) { l.unshift((n & 7) + 1); n >>= 3; } lines.push(l); }
  if (v[1] > 7 || v[2] > 15 || v[3] > 15) return null;
  const o = { season: v[0] >> 3, kite: v[0] & 7, speed: v[1], name: v[2] * 16 + v[3], lines: lines };
  return toCode(o) === s ? o : null;
}
/** Nobody can stay long at the very top: at most a second in one go on the two highest steps. */
export const flyable = (o: Own): boolean => o.lines.every((l) => { let run = 0; return l.every((h) => { run = h > 6 ? run + 1 : 0; return run / SPEEDS[o.speed] <= 1.0001; }); });
export const ownPhrases = (o: Own): Phrase[] => o.lines.map((l, i) => ({ options: [notesOf(l)], how: 'hum', which: i % 2 ? 'b' : 'a' }));
