// One clearing: who lies where, how long each still sleeps, and what a dart does. No drawing, no chance.
// Columns from the left, rows from the bottom (row 0 is next to the player), both from 0.

export type Kind = 'hare' | 'tanuki' | 'deer' | 'owl' | 'hog' | 'sheep' | 'bear';
export type Charm = 'herb' | 'soft' | 'long' | 'strong' | 'shoes' | 'spare' | 'song';
export const SLEEP: Record<Kind, number> = { hare: 8, tanuki: 6, deer: 9, owl: 8, hog: 8, sheep: 7, bear: 11 };
/** How much an animal counts for the weight of a night. */
export const WEIGHT: Record<Kind, number> = { hare: 1, sheep: 1.2, tanuki: 1.5, hog: 1.5, owl: 1.8, deer: 2, bear: 2.5 };
export interface Animal { kind: Kind; x: number; y: number; /** Row it came from. */ home: number; /** Beats it still sleeps, 0 is awake. */ n: number; /** Beats it stays drowsy after a first dart. */ drowsy: number }
export interface State { all: Animal[]; me: number; darts: number; cakes: number; woke: number; song: boolean; beats: number; done: boolean }
export interface Field { w: number; h: number; cold: number; charms: Charm[]; fire: [x: number, y: number] | null }
export type Dir = -1 | 0 | 1;
/** What happened, in order, for the eyes and ears. */
export type News =
  | { is: 'pass' } | { is: 'dart'; col: number; dir: Dir; to: [x: number, y: number]; hit: number[] } | { is: 'sleep'; i: number; n: number } | { is: 'drowsy'; i: number } | { is: 'spikes'; i: number } | { is: 'never'; i: number } | { is: 'noise'; i: number; by: number } | { is: 'yawn'; i: number; by: number }
  | { is: 'wake'; i: number; to: [x: number, y: number] } | { is: 'cake'; i: number; to: [x: number, y: number] } | { is: 'beat'; n: number[] } | { is: 'hoot'; i: number } | { is: 'done' };

export const copy = (s: State): State => ({ ...s, all: s.all.map((a) => ({ ...a })) });
const near = (a: { x: number; y: number }, x: number, y: number, r = 1): boolean => Math.abs(a.x - x) <= r && Math.abs(a.y - y) <= r;
const count = (f: Field, c: Charm): number => f.charms.filter((v) => v === c).length;
/** How long an animal sleeps where it lies; nothing or less: the cold keeps it awake. */
export const lasts = (f: Field, a: Animal): number => SLEEP[a.kind] + count(f, 'herb') - (f.fire && near(a, f.fire[0], f.fire[1]) ? 0 : f.cold);
export const reach = (f: Field): number => f.charms.includes('shoes') ? 3 : 1;
export const twice = (f: Field, k: Kind): boolean => (k === 'deer' || k === 'bear') && !f.charms.includes('strong');
/** The cells a dart flies over, from near to far. */
export function way(f: Field, col: number, dir: Dir): [number, number][] { const out: [number, number][] = []; for (let y = 0, x = col + dir; y < f.h && x >= 0 && x < f.w; y++, x += dir) out.push([x, y]); return out; }
/** Whom it meets: the first one awake, or the first two through the long pipe. */
export function meets(f: Field, s: State, col: number, dir: Dir): number[] { const out: number[] = [], most = f.charms.includes('long') ? 2 : 1; for (const [x, y] of way(f, col, dir)) { const i = s.all.findIndex((a) => a.x === x && a.y === y && !a.n); if (i >= 0) { out.push(i); if (out.length === most || s.all[i].kind === 'hog' && !dir) break; } } return out; }

/** One beat goes by for everybody but those who have only just fallen asleep. */
function beat(f: Field, s: State, but: number[], news?: News[]): void {
  s.beats++; const loud = s.all.filter((a) => a.kind === 'bear' && a.n), up: number[] = [];
  s.all.forEach((a, i) => { if (a.drowsy && !but.includes(i)) a.drowsy--; if (!a.n || but.includes(i)) return; a.n -= 1 + loud.filter((b) => b !== a && near(a, b.x, b.y)).length; if (a.n <= 0) { a.n = 0; up.push(i); } }); news?.push({ is: 'beat', n: s.all.map((a) => a.n) });
  up.sort((i, k) => s.all[i].y - s.all[k].y || s.all[i].x - s.all[k].x);
  for (const i of up) {
    const a = s.all[i], free = (x: number, y: number): boolean => !s.all.some((b) => b !== a && b.x === x && b.y === y); s.woke++;
    if (a.y > 0) { if (free(a.x, a.y - 1)) a.y--; news?.push({ is: 'wake', i: i, to: [a.x, a.y] }); }
    else { s.cakes--; let y = a.home; if (!free(a.x, y)) for (y = f.h - 1; y > 0 && !free(a.x, y); y--); a.y = y; news?.push({ is: 'cake', i: i, to: [a.x, a.y] }); }
    if (a.kind === 'owl') { news?.push({ is: 'hoot', i: i }); s.all.forEach((b, k) => { if (b !== a && b.n > 1 && near(b, a.x, a.y, 2)) { const by = Math.min(2, b.n - 1); b.n -= by; news?.push({ is: 'noise', i: k, by: by }); } }); }
  }
}
/** Blows one dart; changes the state. */
export function blow(f: Field, s: State, col: number, dir: Dir, news?: News[]): void {
  if (Math.abs(col - s.me) > reach(f)) { news?.push({ is: 'pass' }); beat(f, s, [], news); } s.me = col; s.darts--;
  const hit = meets(f, s, col, dir), path = way(f, col, dir), end = hit.length ? s.all[hit[hit.length - 1]] : null, slept: number[] = [], but: number[] = []; news?.push({ is: 'dart', col: col, dir: dir, to: end ? [end.x, end.y] : path[path.length - 1] ?? [col, 0], hit: hit });
  for (const i of hit) {
    const a = s.all[i]; if (a.kind === 'hog' && !dir) { news?.push({ is: 'spikes', i: i }); continue; }
    if (twice(f, a.kind) && !a.drowsy) { a.drowsy = 4; but.push(i); news?.push({ is: 'drowsy', i: i }); continue; }
    a.drowsy = 0; const n = lasts(f, a); if (n <= 0) { news?.push({ is: 'never', i: i }); continue; } a.n = n; slept.push(i); but.push(i); news?.push({ is: 'sleep', i: i, n: n });
  }
  for (const i of slept) { const a = s.all[i], less = f.charms.includes('soft') ? 1 : 2; s.all.forEach((b, k) => { if (!b.n || k === i || slept.includes(k) || !near(b, a.x, a.y)) return; if (a.kind === 'sheep') { b.n += 2; news?.push({ is: 'yawn', i: k, by: 2 }); } else { const by = Math.min(less, b.n - 1); if (by) { b.n -= by; news?.push({ is: 'noise', i: k, by: by }); } } }); }
  if (!asleep(s)) beat(f, s, but, news); else s.beats++;
  if (asleep(s)) { s.done = true; news?.push({ is: 'done' }); }
}
export const asleep = (s: State): boolean => s.all.every((a) => a.n > 0);
export function sing(s: State): void { s.song = false; for (const a of s.all) if (a.n) a.n += 2; }
export const over = (s: State): '' | 'won' | 'lost' => s.done ? 'won' : s.darts <= 0 || s.cakes <= 0 ? 'lost' : '';
export function dice(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = s + 0x6d2b79f5 >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
