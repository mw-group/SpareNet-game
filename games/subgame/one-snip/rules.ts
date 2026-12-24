// Folding, snipping, opening, and the least number of snips. Nothing here knows about the screen.
// The paper has 12 x 12 cells, numbered row by row from the upper left corner. All four folds go through its middle.
// V: the right half comes over the left. H: the lower half over the upper. D: over the line from upper left to lower right, the lower left stays. A: over the other diagonal, the upper left stays.

export type Fold = 'V' | 'H' | 'D' | 'A';
export const N = 12, CELLS = 144;
/** The only orders in which edge meets edge. Each may stop early. */
export const ORDERS = ['VHD', 'HVD', 'DAH', 'ADH'];
export const nextFolds = (done: string): Fold[] => [...new Set(ORDERS.filter((o) => o.startsWith(done) && o.length > done.length).map((o) => o[done.length] as Fold))];

/** Where a cell lies when the paper is folded once: its twin on the other side of the fold. */
export function twin(f: Fold, c: number): number {
  const x = c % N, y = Math.floor(c / N);
  return f === 'V' ? y * N + N - 1 - x : f === 'H' ? (N - 1 - y) * N + x : f === 'D' ? x * N + y : (N - 1 - x) * N + N - 1 - y;
}
/** Whether a cell belongs to the part that stays below when this fold is made. Cells on a diagonal belong to it as well. */
export function stays(f: Fold, c: number): boolean {
  const x = c % N, y = Math.floor(c / N);
  return f === 'V' ? x < 6 : f === 'H' ? y < 6 : f === 'D' ? x <= y : x + y <= N - 1;
}
export const inHand = (folds: string, c: number): boolean => [...folds].every((f) => stays(f as Fold, c));
/** All the holes one snipped cell gives, when the paper still has these folds. */
export function shadows(folds: string, c: number): number[] {
  let all = [c];
  for (let i = folds.length - 1; i >= 0; i--) all = [...new Set([...all, ...all.map((x) => twin(folds[i] as Fold, x))])];
  return all;
}

// ───────── Scissors ─────────

/** 0 dot, 1 pair, 2 corner, 3 square, 4 bar, 5 step: cells as [x, y] for every way to hold them. */
const BASE: [number, number][][] = [[[0, 0]], [[0, 0], [1, 0]], [[0, 0], [0, 1], [1, 1]], [[0, 0], [1, 0], [0, 1], [1, 1]], [[0, 0], [1, 0], [2, 0]], [[0, 0], [1, 0], [1, 1], [2, 1]]];
const tidy = (s: [number, number][]): [number, number][] => { const a = Math.min(...s.map((p) => p[0])), b = Math.min(...s.map((p) => p[1])); return s.map(([x, y]): [number, number] => [x - a, y - b]).sort((p, q) => p[1] - q[1] || p[0] - q[0]); };
const same = (a: [number, number][], b: [number, number][]): boolean => JSON.stringify(a) === JSON.stringify(b);
/** First the four turns, then the four turns of the other side, without repeats. */
export const HOLDS: [number, number][][][] = BASE.map((s) => {
  const all: [number, number][][] = [];
  for (const flip of [1, -1]) { let q = s.map(([x, y]): [number, number] => [x * flip, y]); for (let i = 0; i < 4; i++) { const t = tidy(q); if (!all.some((o) => same(o, t))) all.push(t); q = q.map(([x, y]): [number, number] => [-y, x]); } }
  return all;
});
/** How the same scissors lie after a quarter turn, or on their other side. */
export function turned(tool: number, hold: number, flip: boolean): number {
  const t = tidy(HOLDS[tool][hold].map(([x, y]): [number, number] => (flip ? [-x, y] : [-y, x])));
  return HOLDS[tool].findIndex((h) => same(h, t));
}
/** The cells of one snip with its upper left corner at x, y; null if it leaves the paper in the hand. */
export function snipAt(folds: string, tool: number, hold: number, x: number, y: number): number[] | null {
  const out: number[] = [];
  for (const [dx, dy] of HOLDS[tool][hold]) { const u = x + dx, v = y + dy; if (u < 0 || v < 0 || u >= N || v >= N || !inHand(folds, v * N + u)) return null; out.push(v * N + u); }
  return out;
}

// ───────── The least number of snips ─────────

export interface Snip { folds: string; tool: number; hold: number; x: number; y: number }
export interface Level { holes: number[]; folds: number; tools: number[]; least: number; flat: number }
const bit = (c: number): bigint => 1n << BigInt(c);
export const maskOf = (cells: number[]): bigint => cells.reduce((m, c) => m | bit(c), 0n);
const count = (m: bigint): number => { let n = 0; while (m) { m &= m - 1n; n++; } return n; };

/** Every snip that cuts nothing too much, for one order of folds; those that are part of a larger one are left out. */
function useful(order: string, goal: bigint, tools: number[]): { mask: bigint; snip: Snip }[] {
  const all = new Map<bigint, Snip>();
  for (let k = order.length; k >= 0; k--) {
    const folds = order.slice(0, k);
    for (const tool of tools) HOLDS[tool].forEach((_h, hold) => {
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const cells = snipAt(folds, tool, hold, x, y);
        if (!cells) continue;
        const mask = maskOf(cells.flatMap((c) => shadows(folds, c)));
        if ((mask & ~goal) === 0n && !all.has(mask)) all.set(mask, { folds: folds, tool: tool, hold: hold, x: x, y: y });
      }
    });
  }
  const list = [...all].map(([mask, snip]) => ({ mask: mask, snip: snip }));
  return list.filter((a) => !list.some((b) => b.mask !== a.mask && (a.mask & ~b.mask) === 0n));
}
export function solve(holes: number[], folds: number, tools: number[], limit = 9): { order: string; snips: Snip[] } | null {
  const goal = maskOf(holes), orders = [...new Set(ORDERS.map((o) => o.slice(0, folds)))], lists = orders.map((o) => useful(o, goal, tools));
  for (let n = 1; n <= limit; n++) for (let i = 0; i < orders.length; i++) {
    const list = lists[i], by = new Map<number, { mask: bigint; snip: Snip }[]>();
    for (const c of holes) by.set(c, list.filter((a) => a.mask & bit(c)));
    if (holes.some((c) => !by.get(c)?.length)) continue;
    const big = Math.max(...list.map((a) => count(a.mask))), used: Snip[] = [], dead = new Set<string>();
    const go = (left: bigint, rest: number): boolean => {
      if (!left) return true;
      if (rest === 0 || count(left) > rest * big) return false;
      const key = left + ':' + rest;
      if (dead.has(key)) return false;
      let few: { mask: bigint; snip: Snip }[] | null = null;
      for (const c of holes) if (left & bit(c)) { const b = by.get(c)!; if (!few || b.length < few.length) few = b; }
      for (const a of few!) { used.push(a.snip); if (go(left & ~a.mask, rest - 1)) return true; used.pop(); }
      dead.add(key);
      return false;
    };
    if (go(goal, n)) return { order: orders[i], snips: used.slice().sort((a, b) => b.folds.length - a.folds.length) };
  }
  return null;
}

// ───────── A pattern for every day ─────────

const dice = (seed: number): (() => number) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export function daily(day: number): Level {
  const r = dice(day * 6151 + 409), pick = (n: number): number => Math.floor(r() * n);
  let spare: Level | null = null;
  for (let go = 0; go < 60; go++) {
    const order = ORDERS[pick(4)], folds = 2 + pick(2), tools = [1, 2, 3, 4, 5].sort(() => r() - 0.5).slice(0, 2 + pick(2)).sort(), n = 3 + pick(3), holes = new Set<number>();
    for (let i = 0, tries = 0; i < n && tries < 300; tries++) {
      const k = Math.max(0, folds - (i < 2 ? 0 : pick(3))), f = order.slice(0, k), tool = tools[pick(tools.length)], cells = snipAt(f, tool, pick(HOLDS[tool].length), pick(N), pick(N));
      if (!cells || cells.some((c) => holes.has(c))) continue;
      for (const c of cells) for (const x of shadows(f, c)) holes.add(x);
      i++;
    }
    if (holes.size > 84 || holes.size < 16) continue;
    const list = [...holes].sort((a, b) => a - b), a = solve(list, folds, tools, 5);
    if (!a || a.snips.length < 3) continue;
    const b = solve(list, folds - 1, tools, a.snips.length + 1), l: Level = { holes: list, folds: folds, tools: tools, least: a.snips.length, flat: b ? b.snips.length : a.snips.length + 2 };
    if (l.flat >= l.least + 2) return l;
    spare = spare ?? l;
  }
  return spare as Level;
}
