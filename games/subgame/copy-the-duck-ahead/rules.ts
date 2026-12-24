// A brood of ducklings and what each of them copies. No drawing in here. check.mjs walks through all twenty-four broods.
// A duckling is a row of habits, from the top down: true = does it. In a walk everybody looks at the one ahead as it was in the
// morning, finds the first habit from the top that differs, and takes it over. The first one looks at the mother, who never changes.

export const HABITS = ['swim', 'line', 'call', 'stone'] as const;
export type Kind = '' | 'quick' | 'stubborn';
export type Duck = boolean[];
export interface Brood { id: number; mom: Duck; ducks: Duck[]; kind: Kind[]; want: Duck[]; days: number; way: number[][] }
const D = (s: string): Duck => [...s].map((c) => c === '1');
// mother | ducks | wanted | days | quick duck, stubborn duck | one shortest way (order behind the mother, day by day)
const TABLE = `01|10 01|11|1||01
10|01 00|11 10|2||01 01
011|100 010|001|2||10 01
11|01 00 01|10 11|2||012 021
011|100 001 101|010|2||012 012
110|010 001 000|111 010|2||012 102
011|100 111 110|011 101|3||012 012 021
110|110 001 001|100|3|q0|120 021 021
111|100 001 000|011 111|3|q1|012 021 102
100|001 110 101|010 110|3||012 012 210
010|010 011 101 010|100|3||0123 0321 0213
110|001 011 010 010|100 101|3||0123 0132 1032
110|001 001 110 011|110 100|3||0123 0123 0123
101|000 101 010 101|111|3|s2|0123 0123 0132
101|110 101 011 011|001 101|3|s1|0123 0132 1203
110|010 011 001|100 101 110|3||120 102 012
100|001 111 111 011|110 111 100|3||0123 0213 1023
011|011 100 011 101|100 001|4|q1s3|0123 1032 0123 2031
001|000 010 000 101 000|111 010|3||01234 01423 01234
011|100 101 000 110 100|111 001 100|3||01423 10423 03241
0010|1000 1101 0001 1101|0111 0010|4||0123 0123 0132 0231
1000|0001 0001 1101 0011|0010|4||0123 0123 1320 1203
1101|0000 1011 1100 0101|1010 1011|4|q3|0123 0123 0132 0321
110|001 001 001 000 000|011 010 001|4|s2|01234 01234 01234 21304`;
export const BROODS: Brood[] = TABLE.split('\n').map((row, i) => {
  const [mom, ducks, want, days, special, way] = row.split('|'), all = ducks.split(' ').map(D), kind = all.map((): Kind => ''); for (const m of special.matchAll(/([qs])(\d)/g)) kind[Number(m[2])] = m[1] === 'q' ? 'quick' : 'stubborn';
  return { id: i + 1, mom: D(mom), ducks: all, kind: kind, want: want.split(' ').map(D), days: Number(days), way: way.split(' ').map((o) => [...o].map(Number)) };
});
/** Which habits this one takes over today from the one ahead. */
export function learns(me: Duck, ahead: Duck, kind: Kind): number[] { const out: number[] = [], many = kind === 'stubborn' ? 0 : kind === 'quick' ? 2 : 1; for (let i = 0; i < me.length && out.length < many; i++) if (me[i] !== ahead[i]) out.push(i); return out; }
export const after = (me: Duck, ahead: Duck, kind: Kind): Duck => { const l = learns(me, ahead, kind); return me.map((v, i) => (l.includes(i) ? ahead[i] : v)); };
/** One walk. `order` holds the numbers of the ducklings, the one right behind the mother first. */
export const walk = (mom: Duck, ducks: Duck[], kind: Kind[], order: number[]): Duck[] => { const next = ducks.slice(); order.forEach((n, i) => { next[n] = after(ducks[n], i ? ducks[order[i - 1]] : mom, kind[n]); }); return next; };
export const same = (a: Duck, b: Duck): boolean => a.every((v, i) => v === b[i]);
/** For every basket the duckling that fits it, or null while one is missing. Wanted looks are all different, so the first will do. */
export function fits(ducks: Duck[], want: Duck[]): (number | null)[] { const used = new Set<number>(); return want.map((w) => { const n = ducks.findIndex((d, i) => !used.has(i) && same(d, w)); if (n < 0) return null; used.add(n); return n; }); }
export const done = (ducks: Duck[], want: Duck[]): boolean => fits(ducks, want).every((n) => n !== null);
/** What one could have looked like yesterday, and what walked ahead (null = does not matter), to become this today. */
export function before(want: Duck): { me: Duck; ahead: (boolean | null)[] }[] { return [...want.map((_, k) => ({ me: want.map((v, i) => (i === k ? !v : v)), ahead: want.map((v, i) => (i <= k ? v : null)) })), { me: want.slice(), ahead: want.slice() }]; }

const code = (d: Duck): number => d.reduce((a, v, i) => a | (v ? 1 << i : 0), 0), read = (c: number, n: number): Duck => Array.from({ length: n }, (_, i) => !!(c & (1 << i)));
export const orders = (n: number): number[][] => { if (n === 1) return [[0]]; const out: number[][] = []; const go = (a: number[], left: number[]): void => { if (!left.length) { out.push(a); return; } left.forEach((v, i) => go([...a, v], [...left.slice(0, i), ...left.slice(i + 1)])); }; go([], Array.from({ length: n }, (_, i) => i)); return out; };
/** The fewest days, by trying every order of every day; -1 when it cannot be done within `most`. Ducklings that are alike in kind and look count as one. */
export function fewest(mom: Duck, ducks: Duck[], kind: Kind[], want: Duck[], most = 6): { days: number; way: number[][] } {
  const n = ducks.length, h = mom.length, key = (c: number[]): string => { const plain = c.filter((_, i) => !kind[i]).sort((a, b) => a - b); return plain.join() + '|' + c.filter((_, i) => kind[i]).join(); }, all = orders(n);
  let level: { c: number[]; way: number[][] }[] = [{ c: ducks.map(code), way: [] }]; const seen = new Set([key(level[0].c)]); if (done(ducks, want)) return { days: 0, way: [] };
  for (let day = 1; day <= most && level.length; day++) { const next: typeof level = []; for (const s of level) for (const o of all) { const d = walk(mom, s.c.map((v) => read(v, h)), kind, o), c = d.map(code), k = key(c); if (seen.has(k)) continue; seen.add(k); const way = [...s.way, o]; if (done(d, want)) return { days: day, way: way }; next.push({ c: c, way: way }); } level = next; } return { days: -1, way: [] };
}
/** The question of the day: the same for everybody, always solvable in three or four days. */
export function today(day: number): Brood {
  let s = (day * 2654435761) >>> 0; const U = (): number => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, one = (h: number): Duck => Array.from({ length: h }, () => U() < 0.5);
  for (let k = 0; k < 400; k++) { const h = 3, n = 4 + (day % 2), mom = one(h), ducks = Array.from({ length: n }, () => one(h)), kind = ducks.map((): Kind => ''), odd = Math.floor(U() * 3); if (odd) kind[Math.floor(U() * n)] = odd === 1 ? 'quick' : 'stubborn'; const want = [one(h), one(h)]; if (same(want[0], want[1])) continue; const f = fewest(mom, ducks, kind, want, 4); if (f.days >= 3) return { id: 0, mom: mom, ducks: ducks, kind: kind, want: want, days: f.days, way: f.way }; }
  return { ...BROODS[9], id: 0 };
}
/** Days one may use: the fewest and two more. After five rains the mother shows the first morning. */
export const SPARE = 2, RAINS = 5;
/** Stars that open the next pair of broods, and at the end the whole line. */
export const GATES = [3, 6, 10, 13, 15, 19, 21, 26, 27, 32, 34, 37];
export const FISH = 5;
export const TOOLS = [['tags', 15], ['glasses', 20], ['books', 25], ['stream', 30], ['own', 40]] as const;
export type Tool = (typeof TOOLS)[number][0];
/** Things for the pond, for the fish that are left. */
export const POND = [['bridge', 15], ['lamp', 15], ['lily', 15], ['bench', 20]] as const;
