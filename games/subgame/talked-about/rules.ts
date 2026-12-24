// A name in three parts, and what becomes of it when somebody else tells it. Towns, deeds, doors. No pictures here.
/** Strength, kindness, skill: each from -3 to 3. */
export type Name = [number, number, number];
export type Teller = 'carter' | 'pedlar' | 'story' | 'granny' | 'kid' | 'mute';
export interface Door { need: Name; tickets: number }
export interface Town { deeds: Name[]; tellers: Teller[]; doors: Door[] }

export const clamp = (n: Name): Name => n.map((v) => Math.max(-3, Math.min(3, v))) as Name;
export const plus = (a: Name, b: Name): Name => clamp([a[0] + b[0], a[1] + b[1], a[2] + b[2]]);
/** The part people notice: farthest from nothing; of equals the first. -1 when nobody has heard anything. */
export function loudest(n: Name): number { let k = -1, most = 0; n.forEach((v, i) => { if (Math.abs(v) > most) { most = Math.abs(v); k = i; } }); return k; }
const calm = (v: number): number => v - Math.sign(v);
export function tell(t: Teller, n: Name): Name {
  const m = n.slice() as Name, k = loudest(n);
  if (t === 'carter') { if (k >= 0) m[k] += Math.sign(m[k]); }
  else if (t === 'pedlar') m[0] = 0;
  else if (t === 'story') { m[0] = n[1]; m[1] = n[2]; m[2] = n[0]; }
  else if (t === 'granny') { if (k >= 0) m[k] = calm(m[k]); m[1]++; }
  else if (t === 'kid') { if (k >= 0) m[k] = -m[k]; }
  else return m.map(calm) as Name;
  return clamp(m);
}
/** A wish of a door: above nothing means at least, below nothing at most, nothing means it does not matter. */
export const opens = (d: Door, n: Name): boolean => d.need.every((w, i) => (w > 0 ? n[i] >= w : w < 0 ? n[i] <= w : true));
export const worth = (t: Town, n: Name): number => t.doors.reduce((s, d) => s + (opens(d, n) ? d.tickets : 0), 0);

const D = (a: Name, b: Name, c: Name): Door[] => [{ need: a, tickets: 1 }, { need: b, tickets: 2 }, { need: c, tickets: 3 }];
export const TOWNS: Town[] = [
  { deeds: [[0, 0, 1], [0, 1, 0], [1, 0, 0]], tellers: ['carter'], doors: [] },
  { deeds: [[0, 0, 1], [1, -1, 1], [-2, 1, 0]], tellers: ['carter', 'pedlar'], doors: D([0, 0, 2], [0, 1, 0], [1, 0, 0]) },
  { deeds: [[1, -1, 1], [-1, 1, 1], [-1, 0, 2]], tellers: ['carter', 'granny'], doors: D([0, 2, 0], [1, 0, 1], [0, 0, 2]) },
  { deeds: [[2, -1, 0], [1, 0, 0], [-2, 1, 0]], tellers: ['pedlar', 'story'], doors: D([0, 1, 2], [2, 0, 1], [0, 2, 1]) },
  { deeds: [[1, 0, 0], [2, -1, 0], [2, 0, -1], [0, 1, -2]], tellers: ['kid', 'carter'], doors: D([0, -1, 0], [1, 2, 0], [2, 0, 3]) },
  { deeds: [[1, 0, 0], [0, 1, 0], [0, 2, -1], [0, -1, 2]], tellers: ['granny', 'story'], doors: D([0, 1, 0], [0, 2, 1], [-2, -1, 0]) },
  { deeds: [[-2, 1, 0], [-1, 0, 2], [0, 2, -1], [1, -1, 1]], tellers: ['kid', 'pedlar', 'carter'], doors: D([3, 0, -2], [0, 0, 1], [3, 0, 0]) },
  { deeds: [[1, -1, 1], [2, -1, 0], [0, -1, 2], [0, 0, 1]], tellers: ['mute', 'story', 'kid'], doors: D([0, 3, 1], [1, 3, 0], [3, 3, 0]) },
  { deeds: [[0, 2, -1], [1, 1, -1], [0, -1, 2], [0, 1, 0]], tellers: ['granny', 'kid', 'carter'], doors: D([0, 0, 3], [0, 3, 0], [-1, 3, 0]) },
  { deeds: [], tellers: [], doors: D([3, 3, 0], [0, 2, 3], [0, 0, 3]) },
];
export const LAST = TOWNS.length - 1;
export const after = (town: number, n: Name, deed: number, teller: number): Name => tell(TOWNS[town].tellers[teller], plus(n, TOWNS[town].deeds[deed]));

/** The most tickets from here on, looking so many towns ahead; and the way there. `value` says what a town is worth. */
export function best(town: number, n: Name, far = 99, value: (town: number, n: Name) => number = (t, m) => worth(TOWNS[t], m), memo = new Map<string, { sum: number; deed: number; teller: number }>()): { sum: number; deed: number; teller: number } {
  if (town === LAST || far === 0) return { sum: 0, deed: 0, teller: 0 };
  const key = town + '|' + n + '|' + far, old = memo.get(key);
  if (old) return old;
  let top = { sum: -1, deed: 0, teller: 0 };
  TOWNS[town].deeds.forEach((_d, i) => TOWNS[town].tellers.forEach((_t, k) => { const m = after(town, n, i, k), v = value(town + 1, m) + best(town + 1, m, far - 1, value, memo).sum; if (v > top.sum) top = { sum: v, deed: i, teller: k }; }));
  memo.set(key, top);
  return top;
}
/** A way from here that opens one door, if there is any. */
export function wayTo(town: number, n: Name, goal: number, door: number): { deed: number; teller: number }[] | null {
  if (town === goal) return opens(TOWNS[goal].doors[door], n) ? [] : null;
  const seen = new Set<string>();
  const walk = (t: number, m: Name): { deed: number; teller: number }[] | null => {
    if (t === goal) return opens(TOWNS[goal].doors[door], m) ? [] : null;
    const key = t + '|' + m; if (seen.has(key)) return null; seen.add(key);
    for (let i = 0; i < TOWNS[t].deeds.length; i++) for (let k = 0; k < TOWNS[t].tellers.length; k++) { const w = walk(t + 1, after(t, m, i, k)); if (w) return [{ deed: i, teller: k }, ...w]; }
    return null;
  };
  return walk(town, n);
}
