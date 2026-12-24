// One Thing Apart, the rules: who may stand beside whom, pieces of a parade and how they join.
// A musician is four things, each one of three: hat, coat, instrument, pet. Written as four digits, '0121'.

/** 'then' is the hat put on halfway: whoever stands before sees the first hat, whoever comes after sees the other. */
export interface Man { look: number[]; then?: number }
export interface Parade { men: Man[]; /** Places in men; -1 for none. */ first: number; last: number; ring: boolean }
export type Chain = number[];

export const man = (code: string): Man => ({ look: [...code.slice(0, 4)].map(Number), ...(code.length > 4 ? { then: Number(code[4]) } : {}) });
/** Which things differ when b walks behind a. */
export function differ(a: Man, b: Man): number[] {
  const out: number[] = [];
  for (let i = 0; i < 4; i++) if ((i === 0 && a.then !== undefined ? a.then : a.look[i]) !== b.look[i]) out.push(i);
  return out;
}
export const follows = (p: Parade, a: number, b: number): boolean => a !== b && differ(p.men[a], p.men[b]).length === 1;
/** Either order. */
export const friends = (p: Parade, a: number, b: number): boolean => follows(p, a, b) || follows(p, b, a);
export const holds = (p: Parade, c: Chain): boolean => c.every((m, i) => (!i || follows(p, c[i - 1], m)) && (m !== p.first || i === 0) && (m !== p.last || i === c.length - 1));

/** Puts piece a to the left or the right of piece b, turned round if only that fits. Null when it does not. */
export function join(p: Parade, a: Chain, b: Chain, side: 'left' | 'right'): Chain | null {
  const back = (c: Chain): Chain => c.slice().reverse(), ways = [[a, b], [back(a), b], [a, back(b)], [back(a), back(b)]];
  for (const [x, y] of ways) { const c = side === 'left' ? [...x, ...y] : [...y, ...x]; if (holds(p, c)) return c; }
  return null;
}
/** Puts one musician or a piece between two of a piece, after place i. */
export function insert(p: Parade, a: Chain, b: Chain, i: number): Chain | null {
  for (const x of [a, a.slice().reverse()]) { const c = [...b.slice(0, i + 1), ...x, ...b.slice(i + 1)]; if (holds(p, c)) return c; }
  return null;
}
/** The whole parade stands and may march. */
export const complete = (p: Parade, c: Chain): boolean => c.length === p.men.length && holds(p, c) && (p.first < 0 || c[0] === p.first) && (p.last < 0 || c[c.length - 1] === p.last) && (!p.ring || follows(p, c[c.length - 1], c[0]));
/** The same tune for the way back and, in a ring, for every starting place. */
export function tuneOf(p: Parade, c: Chain): string {
  const all: string[] = [], turns = p.ring ? c.length : 1;
  for (let i = 0; i < turns; i++) { const x = [...c.slice(i), ...c.slice(0, i)]; all.push(x.join('.')); if (p.first < 0 && p.last < 0 && !p.men.some((m) => m.then !== undefined)) all.push(x.reverse().join('.')); }
  return all.sort()[0];
}
/** Every order there is, at most `limit`. */
export function orders(p: Parade, limit = Infinity): Chain[] {
  const n = p.men.length, all = p.men.map((_m, a) => a), next = all.map((a) => all.filter((b) => follows(p, a, b))), near = all.map((a) => all.filter((b) => friends(p, a, b)).reduce((m, b) => m | 1 << b, 0)), at: Chain = [], out: Chain[] = [], full = 2 ** n - 1;
  const bits = (v: number): number => { let k = 0; while (v) { v &= v - 1; k++; } return k; };
  /** Can whoever is left still be reached, with at most one loose end? */
  const alive = (used: number, m: number): boolean => {
    const rest = full & ~used, open = rest | 1 << m | (p.ring ? 1 : 0);
    let loose = 0, seen = 1 << m, edge = seen;
    for (let r = rest; r; r &= r - 1) { const k = bits(near[31 - Math.clz32(r & -r)] & open); if (!k) return false; if (k === 1 && (p.ring || ++loose > 1)) return false; }
    while (edge) { let more = 0; for (let e = edge; e; e &= e - 1) more |= near[31 - Math.clz32(e & -e)]; edge = more & rest & ~seen; seen |= edge; }
    return (rest & ~seen) === 0;
  };
  const go = (m: number, used: number): void => {
    if (out.length >= limit || (m === p.last && at.length < n - 1)) return;
    used |= 1 << m;
    if (used !== full && !alive(used, m)) return;
    at.push(m);
    if (at.length === n) { if (complete(p, at)) out.push(at.slice()); } else for (const k of next[m]) if (!(used >> k & 1)) go(k, used);
    at.pop();
  };
  if (p.ring) go(0, 0); else if (p.first >= 0) go(p.first, 0); else for (const i of all) go(i, 0);
  return out;
}

// A parade of one's own: 4 to 20 of the 81 musicians, in a line or a ring. The code holds who is there, not the order.
const LETTERS = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
export function toCode(p: Parade): string {
  let v = BigInt(p.ring ? 1 : 0);
  const have = new Set(p.men.map((m) => m.look[0] * 27 + m.look[1] * 9 + m.look[2] * 3 + m.look[3]));
  for (let i = 0; i < 81; i++) v = v * BigInt(2) + BigInt(have.has(i) ? 1 : 0);
  let s = '', sum = 7;
  for (let i = 0; i < 17; i++) { const d = Number(v % BigInt(32)); s += LETTERS[d]; sum = (sum * 5 + d + 1) % 32; v /= BigInt(32); }
  return s + LETTERS[sum];
}
export function fromCode(code: string): Parade | null {
  const c = [...code.toUpperCase().replace(/[^0-9A-Z]/g, '')].map((k) => LETTERS.indexOf(k));
  if (c.length !== 18 || c.includes(-1)) return null;
  let sum = 7, v = BigInt(0);
  for (let i = 0; i < 17; i++) sum = (sum * 5 + c[i] + 1) % 32;
  if (sum !== c[17]) return null;
  for (let i = 16; i >= 0; i--) v = v * BigInt(32) + BigInt(c[i]);
  const men: Man[] = [];
  for (let i = 80; i >= 0; i--) { if (v % BigInt(2)) men.push({ look: [i / 27 | 0, (i / 9 | 0) % 3, (i / 3 | 0) % 3, i % 3] }); v /= BigInt(2); }
  const p: Parade = { men: mixed(men.reverse(), 5), first: -1, last: -1, ring: v === BigInt(1) };
  return men.length >= 4 && men.length <= 20 && v < BigInt(2) && orders(p, 1).length ? p : null;
}
/** The same mixing every time. */
export function mixed<T>(list: T[], seed: number): T[] {
  const out = list.slice(); let s = seed * 7919 + 13;
  for (let i = out.length - 1; i > 0; i--) { s = (s * 16807) % 2147483647; const k = s % (i + 1); [out[i], out[k]] = [out[k], out[i]]; }
  return out;
}
