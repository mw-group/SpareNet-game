// The Bamboo Tips Over, the rules without any picture: water, bamboo, stones and bowls, wishes, moss.
// check-garden.mjs runs all of it.

/** T tips everything down, L tips left and right by turns, H is the stone that halves a pour, B is a bowl. null is an open outlet. */
export interface Part { k: 'T' | 'L' | 'H' | 'B'; c: number; kids: (Part | null)[]; soft?: boolean; note?: number }
export type Tree = Part | null;
export const SIZES = [2, 3, 4, 5, 6, 8];
export const MOST = 6;

export const T = (c: number, a: Tree): Part => ({ k: 'T', c: c, kids: [a] });
export const L = (c: number, a: Tree, b: Tree): Part => ({ k: 'L', c: c, kids: [a, b] });
export const H = (a: Tree, b: Tree): Part => ({ k: 'H', c: 0, kids: [a, b] });
export const B = (): Part => ({ k: 'B', c: 0, kids: [] });
export const copy = (t: Tree): Tree => (t ? { ...t, kids: t.kids.map(copy) } : null);

/** A place in the tree: which way at every fork. '' is right under the pipe. */
export type Way = string;
export const at = (t: Tree, w: Way): Tree => { for (const c of w) t = t ? t.kids[+c] ?? null : null; return t; };
export function put(t: Tree, w: Way, p: Tree): Tree {
  if (!w) return p;
  if (!t) return t;
  const n = { ...t, kids: [...t.kids] };
  n.kids[+w[0]] = put(n.kids[+w[0]] ?? null, w.slice(1), p);
  return n;
}
export const every = (t: Tree, w: Way = ''): { way: Way; part: Tree }[] => [{ way: w, part: t }, ...(t ? t.kids.flatMap((k, i) => every(k, w + i)) : [])];
export const parts = (t: Tree): number => every(t).filter((v) => v.part && v.part.k !== 'B').length;
export const bowls = (t: Tree): Way[] => every(t).filter((v) => v.part?.k === 'B').map((v) => v.way);

export interface Drop { way: Way; k: 'tip' | 'split' | 'ring' | 'lost' | 'fill'; m: number; side: number }
/** Running water: a spoon a second. */
export class Flow {
  t = 0;
  /** Spoons held, and which side a swing tips to next. */
  held: Record<Way, number> = {}; side: Record<Way, number> = {};
  constructor(readonly tree: Tree, readonly drip = 1) {}
  tick(): Drop[] { this.t++; const out: Drop[] = []; this.pour(this.tree, '', this.drip, out); return out; }
  private pour(p: Tree, w: Way, m: number, out: Drop[]): void {
    if (m <= 0) return;
    if (!p) { out.push({ way: w, k: 'lost', m: m, side: 0 }); return; }
    if (p.k === 'B') { out.push({ way: w, k: 'ring', m: m, side: 0 }); return; }
    if (p.k === 'H') { out.push({ way: w, k: 'split', m: m, side: 0 }); this.pour(p.kids[0], w + '0', Math.ceil(m / 2), out); this.pour(p.kids[1], w + '1', Math.floor(m / 2), out); return; }
    const h = (this.held[w] ?? 0) + m;
    if (h < p.c) { this.held[w] = h; out.push({ way: w, k: 'fill', m: h, side: this.side[w] ?? 0 }); return; }
    this.held[w] = 0;
    const s = p.k === 'L' ? this.side[w] ?? 0 : 0;
    out.push({ way: w, k: 'tip', m: h, side: s });
    if (p.k === 'L') this.side[w] = 1 - s;
    this.pour(p.kids[s], w + s, h, out);
  }
}
export interface Beat { every: number; m: number }
/** What each bowl does once the water has settled; null for a bowl that never keeps an even time (or never rings). */
export function settled(t: Tree, seconds = 1500, drip = 1): Record<Way, Beat | null> {
  const f = new Flow(t, drip), rings: Record<Way, [number, number][]> = {};
  for (const b of bowls(t)) rings[b] = [];
  for (let i = 0; i < seconds; i++) for (const d of f.tick()) if (d.k === 'ring') rings[d.way].push([f.t, d.m]);
  const out: Record<Way, Beat | null> = {};
  for (const b in rings) {
    const l = rings[b].slice(-9), gap = l.length > 3 ? l[1][0] - l[0][0] : 0;
    out[b] = l.length > 3 && l.every((v, i) => v[1] === l[0][1] && (!i || v[0] - l[i - 1][0] === gap)) ? { every: gap, m: l[0][1] } : null;
  }
  return out;
}
const same = (a: Beat, b: Beat): boolean => a.every === b.every && a.m === b.m;
/** Which wish each bowl fulfils: an index into the wishes, or -1. Two bowls never take the same one. */
export function matched(now: Record<Way, Beat | null>, wish: Beat[]): Record<Way, number> {
  const free = wish.map(() => true), out: Record<Way, number> = {};
  for (const b in now) { const n = now[b], i = n ? wish.findIndex((v, k) => free[k] && same(v, n)) : -1; if (i >= 0) free[i] = false; out[b] = i; }
  return out;
}
/** How many times in a row a bowl has to be heard. */
export const heard = (b: Beat): number => (b.every >= 40 ? 2 : 3);

// ───────── the twenty-four corners ─────────
const o = B;
/** One way for each corner; the wishes are computed from it, so the two can never disagree. */
export const WAYS: Part[] = [
  T(4, o()), L(3, o(), o()), T(2, H(o(), o())), T(5, H(o(), o())), L(2, o(), T(8, o())), L(2, o(), L(2, o(), o())),
  T(3, T(8, o())), L(5, o(), H(o(), o())), T(5, H(o(), T(8, o()))), T(3, H(T(8, o()), o())), L(3, o(), T(8, o())), L(3, H(o(), o()), H(o(), o())),
  T(5, T(6, o())), T(3, H(o(), L(2, o(), o()))), L(2, T(3, o()), T(5, T(8, o()))), T(5, H(L(4, o(), T(8, o())), o())), T(2, H(L(2, T(3, o()), o()), o())), L(3, o(), H(o(), L(3, o(), o()))),
  T(3, H(H(T(3, o()), o()), o())), L(2, o(), L(2, H(o(), o()), H(o(), o()))), L(5, o(), H(o(), L(2, o(), o()))), T(6, L(8, L(2, o(), H(o(), o())), o())), L(3, L(2, o(), H(L(8, o(), o()), o())), o()), L(5, L(4, o(), H(L(8, o(), o()), o())), o()),
];
export const wishOf = (t: Tree): Beat[] => { const s = settled(t); return Object.values(s).map((b) => b!).sort((a, b) => a.every - b.every || b.m - a.m); };
export const WISHES: Beat[][] = WAYS.map(wishOf);
/** The first corners bring only what they need; later ones the whole box. */
export const BOX: ('T' | 'L' | 'H')[][] = WAYS.map((_, i) => (i < 1 ? ['T'] : i < 2 ? ['T', 'L'] : ['T', 'L', 'H']));

// ───────── moss ─────────
export const FIRST = 10, PER_SECOND = 0.1, AWAY = 60;
export type Good = 'sand' | 'pad' | 'book' | 'koi' | 'plan' | 'lamp' | 'notes' | 'maple' | 'pipe' | 'snow' | 'chairs' | 'tea';
export const GOODS: { id: Good; cost: number }[] = [{ id: 'sand', cost: 20 }, { id: 'pad', cost: 40 }, { id: 'book', cost: 75 }, { id: 'koi', cost: 115 }, { id: 'plan', cost: 180 }, { id: 'lamp', cost: 220 }, { id: 'notes', cost: 300 }, { id: 'maple', cost: 450 }, { id: 'pipe', cost: 580 }, { id: 'snow', cost: 620 }, { id: 'chairs', cost: 900 }, { id: 'tea', cost: 1200 }];
/** Three corners are open at a time. */
export function open(done: boolean[]): boolean[] { let n = 0; return done.map((d) => d || n++ < 3); }

// ───────── a wish for every day ─────────
export function daily(day: number): { tree: Part; wish: Beat[] } {
  let s = (day * 2654435761) >>> 0;
  const rnd = (n: number): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return Math.floor((s / 4294967296) * n); };
  for (let i = 0; i < 5; i++) rnd(2);
  const make = (n: number): Tree => {
    if (!n) return B();
    const k = 'TLLH'[rnd(4)], c = SIZES[rnd(6)];
    if (k === 'T') return T(c, make(n - 1));
    const l = rnd(n);
    return k === 'L' ? L(c, make(l), make(n - 1 - l)) : H(make(l), make(n - 1 - l));
  };
  for (;;) {
    const t = make(2 + rnd(2)) as Part, b = Object.values(settled(t, 700));
    if (b.length > 1 && b.every((v) => v && v.every <= 60) && b.some((v) => v!.every > 2)) return { tree: t, wish: wishOf(t) };
  }
}
/** All corners together from a dry start: the first second in which every one of them rings, and how many bowls that is. */
export function together(trees: Tree[], most = 7200): { t: number; n: number } | null {
  const f = trees.map((t) => new Flow(t));
  for (let i = 1; i <= most; i++) { let all = true, n = 0; for (const g of f) { const r = g.tick().filter((d) => d.k === 'ring').length; if (!r) all = false; n += r; } if (all) return { t: i, n: n }; }
  return null;
}
