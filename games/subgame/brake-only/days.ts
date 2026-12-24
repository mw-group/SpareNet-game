// Twelve days in the house, the people who live there, and what the tips can buy. check.mjs plays all of it.
import type { Kind, Kit, Rider } from './lift';

export interface Day { floors: number; people: number; seconds: number; quota: number; /** Water for the third button, in buckets of 100 kg. */ buckets: number; kinds: Partial<Record<Kind, number>>; flow?: 'rush' | 'roof'; /** Nobody shows what they weigh. */ blind?: boolean }
export const DAYS: Day[] = [
  { floors: 4, people: 11, seconds: 60, quota: 8, buckets: 5, kinds: {} },
  { floors: 4, people: 14, seconds: 70, quota: 11, buckets: 9, kinds: {} },
  { floors: 4, people: 17, seconds: 75, quota: 14, buckets: 11, kinds: { piano: 2 } },
  { floors: 6, people: 18, seconds: 80, quota: 15, buckets: 8, kinds: { piano: 1 } },
  { floors: 6, people: 20, seconds: 85, quota: 16, buckets: 14, kinds: { piano: 1 }, flow: 'rush' },
  { floors: 6, people: 23, seconds: 90, quota: 18, buckets: 12, kinds: { piano: 1, milk: 3 } },
  { floors: 8, people: 24, seconds: 95, quota: 20, buckets: 12, kinds: { piano: 2, milk: 1 } },
  { floors: 8, people: 26, seconds: 100, quota: 21, buckets: 11, kinds: { piano: 1, balloon: 3 } },
  { floors: 8, people: 29, seconds: 105, quota: 23, buckets: 11, kinds: { piano: 1, traveler: 6 }, blind: true },
  { floors: 8, people: 31, seconds: 110, quota: 24, buckets: 14, kinds: { piano: 1, cat: 3, dog: 2, balloon: 1 } },
  { floors: 10, people: 32, seconds: 115, quota: 25, buckets: 17, kinds: { piano: 2, milk: 2, traveler: 2 } },
  { floors: 10, people: 36, seconds: 120, quota: 29, buckets: 13, kinds: { piano: 1, balloon: 2, cat: 1, dog: 1 }, flow: 'roof' },
];
const KG: Record<Kind, number> = { student: 50, lady: 60, man: 70, baker: 80, grandpa: 60, piano: 180, milk: 90, balloon: -20, traveler: 100, cat: 5, dog: 25, landlady: 70 };
const WAIT: Record<Kind, number> = { student: 40, lady: 45, man: 45, baker: 45, grandpa: 55, piano: 60, milk: 50, balloon: 35, traveler: 45, cat: 999, dog: 35, landlady: 90 };
export const KINDS = Object.keys(KG) as Kind[];
/** A small random row that is the same every time. */
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function person(id: number, kind: Kind, from: number, to: number, at: number, rnd: () => number): Rider { const kg = kind === 'traveler' ? 40 + Math.floor(rnd() * 13) * 10 : KG[kind]; return { id, kind, kg, from, to, at, wait: WAIT[kind], left: WAIT[kind] }; }
function way(n: number, flow: Day['flow'], kind: Kind, rnd: () => number): [number, number] {
  const any = (not: number): number => { let f = not; while (f === not) f = Math.floor(rnd() * n); return f; }, up = 1 + Math.floor(rnd() * (n - 1));
  if (flow === 'rush' && rnd() < 0.7) return [0, up];
  if (flow === 'roof') return rnd() < 0.7 ? [Math.floor(rnd() * (n - 1)), n - 1] : [n - 1, rnd() < 0.6 ? 0 : Math.floor(rnd() * (n - 1))];
  if (kind === 'baker' || (kind === 'piano' && rnd() < 0.6)) { const f = Math.max(1, any(0)); return [f, Math.floor(rnd() * f)]; }
  const f = rnd() < 0.35 ? 0 : any(-1); return [f, any(f)];
}
/** Who comes on that day, and when. Always the same. */
export function guests(i: number): Rider[] {
  const d = DAYS[i], rnd = dice(i * 7 + 11), out: Rider[] = [], kinds: Kind[] = []; for (const [k, n] of Object.entries(d.kinds)) for (let q = 0; q < n!; q++) kinds.push(k as Kind);
  while (kinds.length < d.people - 1) { const r = rnd(); if (r < 0.3 && kinds.length < d.people - 3) kinds.push('student', 'student', 'student'); else kinds.push(r < 0.5 ? 'lady' : r < 0.72 ? 'man' : r < 0.88 ? 'baker' : 'grandpa'); }
  // Groups stay together, everything else is mixed.
  const packs: Kind[][] = []; for (let q = 0; q < kinds.length; q++) if (kinds[q] === 'student') { packs.push(kinds.slice(q, q + 3)); q += 2; } else packs.push([kinds[q]]);
  for (let q = packs.length - 1; q > 0; q--) { const j = Math.floor(rnd() * (q + 1)); [packs[q], packs[j]] = [packs[j], packs[q]]; }
  const last = d.seconds * 0.7; packs.forEach((p, q) => { const at = q < 3 ? q * 0.8 : 1.6 + ((q - 2) / (packs.length - 2)) * (last - 1.6) * (0.9 + rnd() * 0.1), [f, t] = way(d.floors, d.flow, p[0], rnd); for (const k of p) out.push(person(out.length, k, f, t, at, rnd)); });
  if (i === 0) { out.length = 0; const plan: [Kind, number, number, number][] = [['student', 3, 0, 0], ['lady', 0, 3, 0.5], ['man', 0, 2, 7], ['baker', 3, 0, 9], ['student', 1, 3, 15], ['student', 1, 3, 15], ['baker', 3, 1, 20], ['lady', 2, 0, 26], ['man', 0, 3, 32]]; plan.forEach(([k, f, t, at], q) => out.push(person(q, k, f, t, at, rnd))); }
  out.push(person(out.length, 'landlady', d.flow === 'roof' ? 0 : 0, d.floors - 1, last, rnd)); return out;
}
export type Item = 'pipe' | 'seat' | 'brake' | 'door';
export const PRICES: Record<Item, number[]> = { pipe: [18, 28, 40, 54, 70], seat: [40, 90], brake: [22, 34, 48, 64], door: [26, 40, 56] };
export type Owned = Record<Item, number>;
export const kitOf = (o: Owned): Kit => ({ pour: 90 + o.pipe * 24, seats: 3 + o.seat, brake: [5, 6, 7.2, 8.6, 10.4][o.brake], door: [0.42, 0.35, 0.29, 0.23][o.door] });
/** In the house that never closes everybody has the same things. */
export const FAIR: Kit = kitOf({ pipe: 3, seat: 1, brake: 2, door: 2 });
/** The next guest of the endless day, number `id`, after `at` seconds. */
export function nextGuest(id: number, at: number, n: number, rnd: () => number): Rider[] {
  const gap = 60 / Math.min(26, 10 + at / 60), r = rnd(), kind: Kind = r < 0.2 ? 'lady' : r < 0.4 ? 'man' : r < 0.55 ? 'baker' : r < 0.63 ? 'grandpa' : r < 0.7 ? 'piano' : r < 0.75 ? 'milk' : r < 0.8 ? 'balloon' : r < 0.84 ? 'traveler' : r < 0.87 ? 'cat' : r < 0.9 ? 'dog' : 'student', [f, t] = way(n, undefined, kind, rnd), size = kind === 'student' ? 3 : 1, when = at + gap * size * (0.6 + rnd() * 0.8); return Array.from({ length: size }, (_, k) => person(id + k, kind, f, t, when, rnd));
}
