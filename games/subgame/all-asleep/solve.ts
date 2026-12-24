// Lays out a clearing and proves that it can be done: tries every column and direction, keeps the best few and goes on.
import { blow, copy, dice, lasts, twice, type Animal, type Charm, type Dir, type Field, type State } from './rules';
import type { Clearing } from './nights';

export type Move = [col: number, dir: Dir];
/** Darts still needed at the very least, and how far everybody is from sleeping at once. */
export function worth(f: Field, s: State): number {
  let need = 0, v = 0; for (const a of s.all) if (!a.n) need += twice(f, a.kind) && !a.drowsy ? 2 : 1;
  for (const a of s.all) if (a.n) v += 6 - Math.max(0, need + 1 - a.n) * 2.2 + Math.min(4, a.n - need) * 0.25; else { if (a.drowsy) v += 2.4; if (a.kind === 'tanuki') v += 0.7; if (a.kind === 'bear') v -= 1; if (a.kind === 'sheep') v += 0.5; v -= (a.home - a.y) * 0.4; }
  return s.done ? 1e6 + s.darts * 100 - s.woke : v - (3 - s.cakes) * 5;
}
export const moves = (f: Field): Move[] => { const out: Move[] = []; for (let c = 0; c < f.w; c++) for (const d of [0, -1, 1] as Dir[]) if (c + d >= 0 && c + d < f.w) out.push([c, d]); return out; };
const key = (s: State): string => s.all.map((a) => a.x + ',' + a.y + ',' + a.n + ',' + a.drowsy).join('|') + s.me;
/** The shortest way found within `most` darts, or null. */
export function find(f: Field, from: State, most = 16, beam = 25): Move[] | null {
  let rows: { s: State; way: Move[] }[] = [{ s: { ...copy(from), darts: 99, cakes: Math.max(from.cakes, 1) }, way: [] }];
  for (let k = 0; k < most; k++) {
    const next: { s: State; way: Move[]; v: number }[] = [], seen = new Set<string>();
    for (const r of rows) for (const m of moves(f)) { const s = copy(r.s); blow(f, s, m[0], m[1]); if (s.done) return [...r.way, m]; if (s.cakes <= 0) continue; const id = key(s); if (seen.has(id)) continue; seen.add(id); next.push({ s: s, way: [...r.way, m], v: worth(f, s) }); }
    next.sort((a, b) => b.v - a.v); rows = next.slice(0, beam); if (!rows.length) return null;
  }
  return null;
}
export interface Laid { all: Animal[]; few: number; fire: [number, number] | null; way: Move[] }
export const start = (o: Clearing, l: Laid, charms: Charm[], cakes: number): { f: Field; s: State } => ({ f: { w: o.w, h: o.h, cold: o.cold, charms: charms, fire: null }, s: { all: l.all.map((a) => ({ ...a })), me: o.w >> 1, darts: l.few + o.more + 2 * charms.filter((c) => c === 'spare').length, cakes: cakes, woke: 0, song: charms.includes('song'), beats: 0, done: false } });
/** Places for the fire worth trying: those that warm somebody, and not less than another place does. */
export function fires(o: { w: number; h: number }, all: Animal[]): [number, number][] {
  const at: { p: [number, number]; who: number }[] = []; for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) { if (all.some((a) => a.x === x && a.y === y)) continue; let who = 0; all.forEach((a, i) => { if (Math.abs(a.x - x) < 2 && Math.abs(a.y - y) < 2) who |= 1 << i; }); if (who) at.push({ p: [x, y], who: who }); }
  return at.filter((v, i) => !at.some((u, k) => k !== i && (u.who & v.who) === v.who && (u.who !== v.who || k < i))).map((v) => v.p);
}
/** One layout after another until one can be done without any charm. A generator, so that the game can go on drawing. */
export function* lay(o: Clearing, seed: number, fire: boolean): Generator<undefined, Laid> {
  const d = dice(seed);
  for (let t = 0; ; t++) {
    const all: Animal[] = []; for (const kind of o.who) { let x = 0, y = 0; do { x = Math.floor(d() * o.w); y = 1 + Math.floor(d() * (o.h - 1)); } while (all.some((a) => a.x === x && a.y === y)); all.push({ kind: kind, x: x, y: y, home: y, n: 0, drowsy: 0 }); }
    const f: Field = { w: o.w, h: o.h, cold: o.cold, charms: [], fire: null }, s: State = { all: all, me: o.w >> 1, darts: 99, cakes: 3, woke: 0, song: false, beats: 0, done: false }; let best: Laid | null = null;
    for (const p of fire ? fires(o, all) : [null]) { f.fire = p; yield undefined; if (all.some((a) => lasts(f, a) <= 0)) continue; const way = find(f, s, best ? best.few - 1 : 14, 25); if (way && (!best || way.length < best.few)) best = { all: all, few: way.length, fire: p, way: way }; }
    if (best) return best; yield undefined;
  }
}
export function laid(o: Clearing, seed: number, fire: boolean): Laid { const g = lay(o, seed, fire); for (;;) { const v = g.next(); if (v.done) return v.value; } }
