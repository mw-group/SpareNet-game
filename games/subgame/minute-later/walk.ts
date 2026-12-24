// How a morning goes: twelve minutes, 0 to 11. Everybody walks a round of their own, one place a minute. Who leaves later waits at the first place of the round, and can be met there.
export type Place = 'B' | 'K' | 'P' | 'T' | 'W' | 'F';
/** Bridge, bakery, post office, clock tower, well, ferry. */
export const PLACES: Place[] = ['B', 'K', 'P', 'T', 'W', 'F'];
export const LAST = 11, BOAT = [3, 7, 11];
/** Two people at a place; `b` -1 is the ferry, which waits for nobody. */
export interface Wish { a: number; b: number; at: Place }
export interface Day { rounds: Place[][]; wish: Wish[]; avoid: [number, number][]; max: number; blank: Wish | null; rain: boolean }
export const wishOf = (s: string): Wish => ({ a: Number(s[0]), b: s[1] === 'b' ? -1 : Number(s[1]), at: s[2] as Place });
export const dayOf = (rounds: string, wish: string, avoid: string, max: number, blank: string, rain = false): Day => ({
  rounds: rounds.split(' ').map((r) => [...r] as Place[]), wish: wish.split(' ').map(wishOf), avoid: avoid ? avoid.split(' ').map((p) => [Number(p[0]), Number(p[1])] as [number, number]) : [], max, blank: blank ? wishOf(blank) : null, rain,
});

export const at = (round: Place[], late: number, minute: number): Place => round[minute < late ? 0 : (minute - late) % round.length];
/** The minutes at which two of them stand at the same place. */
export function together(d: Day, late: number[], a: number, b: number): { minute: number; at: Place }[] {
  const o: { minute: number; at: Place }[] = [];
  for (let m = 0; m <= LAST; m++) { const p = at(d.rounds[a], late[a], m); if (b < 0 ? p === 'F' && BOAT.includes(m) : p === at(d.rounds[b], late[b], m)) o.push({ minute: m, at: p }); }
  return o;
}
export const when = (d: Day, late: number[], w: Wish): number => together(d, late, w.a, w.b).find((q) => q.at === w.at)?.minute ?? -1;
export const good = (d: Day, late: number[]): boolean => d.wish.every((w) => when(d, late, w) >= 0) && d.avoid.every(([a, b]) => !together(d, late, a, b).length);

/** Every way of leaving, one after the other. */
export function* all(d: Day): Generator<number[]> { const n = d.rounds.length, k = d.max + 1, total = k ** n; for (let i = 0; i < total; i++) { const o: number[] = []; let q = i; for (let j = 0; j < n; j++) { o.push(q % k); q = Math.floor(q / k); } yield o; } }
export const ways = (d: Day): number[][] => { const o: number[][] = []; for (const l of all(d)) if (good(d, l)) o.push(l); return o; };
export const far = (a: number[], b: number[]): number => a.reduce((s, v, i) => s + Math.abs(v - b[i]), 0);
/** The nearest good way from here. */
export const nearest = (good: number[][], from: number[]): number[] => good.reduce((a, b) => (far(b, from) < far(a, from) ? b : a));

/** Where somebody is at any moment: from place `a` to place `b`, `k` of the way. They stand a little at every full minute. */
export function walk(round: Place[], late: number, t: number): { a: Place; b: Place; k: number } {
  const m = Math.min(LAST, Math.floor(t)), a = at(round, late, m), b = at(round, late, Math.min(LAST, m + 1)), f = Math.max(0, Math.min(1, (t - m - 0.2) / 0.6)); return { a, b, k: a === b ? 0 : f * f * (3 - 2 * f) };
}

// ───────── The morning of the day ─────────

export const dice = (seed: number): (() => number) => { let s = (seed ^ 0x9e3779b9) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
/** Like the days 10 to 25: three or four people, two or three meetings, one or two pairs who had better not meet, 1 to 8 ways in a hundred. */
export function make(seed: number): Day {
  const r = dice(seed), int = (n: number): number => Math.floor(r() * n);
  for (;;) {
    const n = 3 + int(2), max = n === 3 ? 5 : 4 + int(2), some = PLACES.slice(0, int(3) ? 6 : 5), rounds = Array.from({ length: n }, () => { const len = 4 + int(3), o: Place[] = []; while (o.length < len) { const p = some[int(some.length)]; if (p !== o[o.length - 1] && !(o.length === len - 1 && p === o[0])) o.push(p); } return o; });
    const d: Day = { rounds, wish: [], avoid: [], max, blank: null, rain: false }, late = rounds.map(() => int(max + 1)), pairs: [number, number][] = []; for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) pairs.push([a, b]);
    const met: Wish[] = []; for (const [a, b] of pairs) { const seen = new Set<Place>(); for (const q of together(d, late, a, b)) if (!seen.has(q.at)) { seen.add(q.at); met.push({ a, b, at: q.at }); } } for (let a = 0; a < n; a++) if (when(d, late, { a, b: -1, at: 'F' }) >= 0) met.push({ a, b: -1, at: 'F' });
    const want = 2 + int(2); while (d.wish.length < want && met.length) d.wish.push(met.splice(int(met.length), 1)[0]); if (d.wish.length < want || d.wish.every((w) => w.b < 0)) continue;
    const apart = pairs.filter(([a, b]) => !together(d, late, a, b).length); if (!apart.length) continue; d.avoid.push(apart[int(apart.length)]);
    const ok = ways(d), share = ok.length / (max + 1) ** n, zero = rounds.map(() => 0); if (share < 0.01 || share > 0.08 || far(nearest(ok, zero), zero) < 3) continue;
    const maybe: Wish[] = []; for (const [a, b] of pairs) for (const p of PLACES) { const w = { a, b, at: p }; if (d.wish.some((q) => q.a === a && q.b === b && q.at === p)) continue; const k = ok.filter((l) => when(d, l, w) >= 0).length; if (k > 0 && k < ok.length * 0.6) maybe.push(w); }
    if (!maybe.length) continue; d.blank = maybe[int(maybe.length)]; return d;
  }
}
export const today = (): number => { const n = new Date(); return n.getFullYear() * 10000 + (n.getMonth() + 1) * 100 + n.getDate(); };
