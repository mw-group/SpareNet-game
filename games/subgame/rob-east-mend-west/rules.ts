// The town, its bricks and the five kinds of visitors. Nothing here is left to chance.
// Pieces of the wall are counted from the top, clockwise; the last one is next to the first.

export type Kind = 'bull' | 'snail' | 'mouse' | 'duck' | 'fox';
export const KINDS: Kind[] = ['bull', 'snail', 'mouse', 'duck', 'fox'];
export interface Troop { kind: Kind; n: number; gate: number }
export interface Town {
  wall: number[];
  /** Carts by day and by night. */
  day: number; night: number;
  /** Towers: where, and how many fewer come to that piece and to its two neighbours. */
  towers: [number, number][];
  nights: Troop[][];
}

const LETTER: Record<string, Kind> = { b: 'bull', s: 'snail', m: 'mouse', d: 'duck', f: 'fox' };
/** "b3@6 s2@1 / m4@2": nights parted by a slash, places counted from 1 as in the table of the design. */
const t = (wall: string, day: number, night: number, towers: string, nights: string): Town => ({
  wall: wall.split('').map(Number), day, night,
  towers: towers ? towers.split(' ').map((q) => { const big = q.endsWith('+'); return [parseInt(q) - 1, big ? 2 : 1] as [number, number]; }) : [],
  nights: nights.split('/').map((l) => l.trim().split(' ').map((q) => { const [a, g] = q.slice(1).split('@'); return { kind: LETTER[q[0]], n: +a, gate: +g - 1 }; })),
});
export const TOWNS: Town[] = [
  t('222222', 3, 1, '', 'b3@3 / b3@5 / b2@6 b2@4'),
  t('222222', 4, 2, '', 'b3@6 / b3@1 / b1@1 b3@2'),
  t('322222', 4, 2, '', 's3@6 / s4@2 / s2@4 s2@2 / s3@4 s2@6'),
  t('322223', 4, 2, '', 'b4@3 / s4@3 / s2@3 s3@1 / b3@4 s2@6'),
  t('32222322', 4, 2, '4', 'm4@2 b2@3 / m2@7 m5@8 / m4@7 b3@8 / m4@1 b4@6'),
  t('32222322', 5, 2, '8', 's4@8 s3@2 / s4@4 m4@1 / m5@7 m3@2 / m4@1 s5@7'),
  t('32322323', 5, 3, '8', 'b1@2 b3@1 / b3@8 d2@7 / b3@2 b2@3 / b2@7 d4@7'),
  t('32322323', 5, 3, '4', 's1@3 d3@3 / b1@2 d3@6 / b2@3 d2@8 / s4@1 d1@2 / b3@5 s2@4'),
  t('32322323', 5, 3, '5', 'm4@1 m4@3 / m3@8 d5@6 / m6@3 d2@3 / m2@8 d6@4 / m2@6 d6@3'),
  t('33323323', 6, 3, '4', 'f2@4 f3@8 / s1@4 f5@5 / f6@6 s1@4 / s2@4 f5@7 / f3@8 s5@3'),
  t('5222252222', 6, 3, '2 4', 'b1@4 m4@8 / s4@10 b2@7 / b4@10 b3@8 / b4@2 m3@2 / b4@1 m4@8'),
  t('5222252222', 6, 3, '8 9', 'f3@8 b3@5 / f3@6 f3@1 / b1@5 f5@8 / f3@10 b4@7 / f4@4 b3@6'),
  t('5222252222', 6, 3, '8 9', 'm4@10 d4@5 / m2@1 s5@10 / m6@7 d2@1 / m4@4 d4@7 / m5@9 s4@8'),
  t('4233242332', 7, 3, '9 10', 'b2@1 d3@3 / b1@1 d4@5 / f3@10 b3@2 / f2@2 f5@4 / b4@8 f3@4'),
  t('6222262222', 7, 3, '4 8', 'f2@1 b3@3 / f2@5 f4@8 / b4@7 f3@6 / b3@5 m4@2 / b4@4 f4@10 / b5@4 m4@7'),
  t('332323323233', 7, 3, '2+ 4', 's2@1 s3@6 / s4@8 s2@6 / b5@9 s1@11 / s5@2 f2@7 / s4@9 b3@3 / b2@11 s6@12'),
  t('332323323233', 7, 3, '2+ 7', 'f2@3 d3@11 / m3@12 f3@7 / m3@4 d3@1 / m4@11 m3@4 / f3@6 d4@1 / m4@1 f4@4'),
  t('332333323333', 8, 3, '5+ 8 11', 'm3@2 s3@2 / b3@5 d3@3 / b4@3 s3@5 / s4@4 s3@8 / s3@7 b5@10 / b4@2 m4@1'),
  t('332333323333', 8, 3, '3+ 7 12', 'f5@5 f1@8 / m3@3 m3@4 / m3@9 d4@8 / m5@10 m2@12 / b5@9 b3@2 / b5@10 m3@8'),
  t('333333333333', 8, 3, '6+ 7 11', 'm6@11 b1@3 / s2@7 m5@5 / s3@4 m5@10 / f2@12 f6@11 / f6@10 f2@12 / b6@8 s3@12 / b2@9 m2@2 s1@8 f2@12 d2@10'),
];
export const SACKS = 10;

export type Aid = 'shift' | 'paint' | 'rags' | 'soup' | 'lamp' | 'mason';
export const AIDS: { id: Aid; price: number; times: number }[] = [
  { id: 'shift', price: 8, times: 2 }, { id: 'paint', price: 12, times: 99 }, { id: 'rags', price: 16, times: 2 },
  { id: 'soup', price: 20, times: 1 }, { id: 'lamp', price: 24, times: 1 }, { id: 'mason', price: 28, times: 1 },
];
export const FLAGS = 12, FLAG = 2;

/** Steps round the town from a to b, the shorter way; below 0 is against the clock. */
export const way = (n: number, a: number, b: number): number => { let d = (((b - a) % n) + n) % n; if (d > n / 2) d -= n; return d; };
/** How far a piece is from a camp; the one that lies clockwise wins when two are as near. */
const near = (n: number, gate: number, i: number): number => { const d = way(n, gate, i); return Math.abs(d) * 2 + (d < 0 ? 1 : 0); };

/** Where everybody goes who looks at a wall of these heights. */
export function goals(seen: number[], troops: Troop[]): number[] {
  const n = seen.length, pick = (gate: number, among: number[], better: (a: number, b: number) => number): number => among.reduce((a, b) => { const v = better(b, a); return v > 0 || (v === 0 && near(n, gate, b) < near(n, gate, a)) ? b : a; });
  const all = seen.map((_, i) => i), three = (c: number): number[] => [c, (c + 1) % n, (c + n - 1) % n], low = (a: number, b: number): number => seen[b] - seen[a], high = (a: number, b: number): number => seen[a] - seen[b];
  const out = troops.map((q) => (q.kind === 'bull' ? pick(q.gate, all, low) : q.kind === 'mouse' ? pick(q.gate, all, high) : q.kind === 'snail' ? pick(q.gate, three(q.gate), low) : q.kind === 'fox' ? pick(q.gate, three((q.gate + n / 2) % n), low) : -1));
  const crowd = seen.map(() => 0); troops.forEach((q, i) => { if (out[i] >= 0) crowd[out[i]] += q.n; });
  troops.forEach((q, i) => { if (out[i] < 0) out[i] = crowd.some((c) => c > 0) ? pick(q.gate, all.filter((k) => crowd[k] > 0), (a, b) => crowd[a] - crowd[b]) : q.gate; });
  return out;
}
/** How many fewer reach each piece because of the towers. */
export function guard(town: Town): number[] { const n = town.wall.length, g = town.wall.map(() => 0); for (const [at, p] of town.towers) for (const d of [-1, 0, 1]) g[(at + d + n) % n] += p; return g; }
/** What is missing at each piece: people who get over. */
export function short(wall: number[], guards: number[], at: number[], troops: Troop[]): number[] {
  const come = wall.map(() => 0); troops.forEach((q, i) => { come[at[i]] += q.n; });
  return wall.map((h, i) => (come[i] ? Math.max(0, come[i] - h - guards[i]) : 0));
}
export const sum = (l: number[]): number => l.reduce((a, b) => a + b, 0);

/** The best the carts of the night can do: bricks from the nearest pieces that can spare them. */
export function mend(wall: number[], guards: number[], at: number[], troops: Troop[], carts: number): { wall: number[]; lost: number } {
  const n = wall.length, come = wall.map(() => 0); troops.forEach((q, i) => { come[at[i]] += q.n; });
  let best = { wall, lost: sum(short(wall, guards, at, troops)) };
  const go = (w: number[], left: number): void => {
    const miss = come.map((c, i) => (c ? c - w[i] - guards[i] : -99)), lost = miss.reduce((a, b) => a + Math.max(0, b), 0);
    if (lost < best.lost) best = { wall: [...w], lost };
    if (!left || !lost || best.lost === 0) return;
    const to = miss.findIndex((m) => m > 0); let tried = 0;
    for (const target of miss.map((m, i) => (m > 0 ? i : -1)).filter((i) => i >= 0)) { if (target !== to && left < 2) { /* one cart may do more good elsewhere */ } for (let d = 1; d <= Math.min(left, n >> 1) && tried < 9; d++) for (const s of [1, -1]) { const from = (target + s * d + n * 2) % n; if (w[from] > 0 && miss[from] < 0) { tried++; const v = [...w]; v[from]--; v[target]++; go(v, left - d); if (best.lost === 0) return; } } }
  };
  go(wall, carts); return best;
}

/** Some way to use the carts of a day. */
export function stir(wall: number[], carts: number, r: () => number): number[] {
  const n = wall.length, w = [...wall]; let left = Math.floor(r() * (carts + 1));
  while (left > 0) { const from = Math.floor(r() * n), far = 1 + Math.floor(r() * Math.min(left, 3)), to = (from + (r() < 0.5 ? far : n - far)) % n; if (w[from] > 0) { w[from]--; w[to]++; } left -= far; }
  return w;
}
export const dice = (a: number) => (): number => { a |= 0; a = (a + 0x6d2b79f5) | 0; let v = Math.imul(a ^ (a >>> 15), 1 | a); v = (v + Math.imul(v ^ (v >>> 7), 61 | v)) ^ v; return ((v ^ (v >>> 14)) >>> 0) / 4294967296; };

export interface Plan { lost: number; days: { seen: number[]; after: number[] }[] }
/** Looks for a way through all nights that loses as little as possible. */
export function solve(town: Town, wide = 24, tries = 160, seed = 1): Plan {
  const r = dice(seed), g = guard(town); let front: { wall: number[]; plan: Plan }[] = [{ wall: town.wall, plan: { lost: 0, days: [] } }];
  for (const troops of town.nights) {
    const next = new Map<string, { wall: number[]; plan: Plan }>();
    for (const f of front) for (let k = 0; k < tries; k++) {
      const seen = k ? stir(f.wall, town.day, r) : f.wall, m = mend(seen, g, goals(seen, troops), troops, town.night), lost = f.plan.lost + m.lost, key = m.wall.join(), old = next.get(key);
      if (!old || old.plan.lost > lost) next.set(key, { wall: m.wall, plan: { lost, days: [...f.plan.days, { seen, after: m.wall }] } });
    }
    const list = [...next.values()], least = Math.min(...list.map((q) => q.plan.lost));
    front = list.filter((q) => q.plan.lost <= least + 1).map((q) => ({ q, v: q.plan.lost * 10 + r() * 5 + Math.max(...q.wall) * 0.4 })).sort((a, b) => a.v - b.v).slice(0, wide).map((q) => q.q);
  }
  return front.reduce((a, b) => (b.plan.lost < a.plan.lost ? b : a)).plan;
}

/** A town without a name: its number is all one needs to stand before the same one. */
export function nameless(code: number): Town {
  for (let turn = 0; turn < 12; turn++) {
    const r = dice(code * 131 + turn * 7919 + 11), pick = (a: number, b: number): number => a + Math.floor(r() * (b - a + 1)), hard = Math.floor(code / 10000), n = [6, 8, 8, 8, 10, 10, 10, 12, 12, 12][hard], many = Math.min(6, 3 + Math.floor(hard / 3) + pick(0, 1));
    const wall = Array.from({ length: n }, () => pick(2, 3)); for (let k = 0; k < hard / 3; k++) { const a = pick(0, n - 1), b = pick(0, n - 1); if (wall[a] > 1) { wall[a]--; wall[b]++; } }
    const spots = wall.map((_, i) => i).sort(() => r() - 0.5).slice(0, n === 6 ? 0 : pick(1, n / 4)), towers = spots.map((q, i) => [q, n === 12 && !i ? 2 : 1] as [number, number]);
    const nights = Array.from({ length: many }, (_, k) => { const gates = wall.map((_, i) => i).sort(() => r() - 0.5), two = k || hard > 2 ? 2 : 1, last = k === many - 1 && hard > 5 ? 3 : two; const l: Troop[] = Array.from({ length: last }, (_, i) => ({ kind: KINDS[Math.floor(r() * Math.min(5, 3 + hard))], n: pick(2, last > 2 ? 3 : 4 + (hard > 4 ? 1 : 0)), gate: gates[i] })); if (l.every((q) => q.kind === 'duck')) l[0].kind = 'bull'; return l; });
    const town: Town = { wall, day: 3 + Math.floor(n / 2) - (n > 8 ? 1 : 0), night: n > 6 ? 3 : 2, towers, nights }, idle = nights.reduce((a, q) => a + sum(short(wall, guard(town), goals(wall, q), q)), 0);
    if (idle >= 2 && solve(town, 10, 90, 3).lost === 0) return town;
  }
  return TOWNS[Math.floor(code / 10000) * 2];
}
