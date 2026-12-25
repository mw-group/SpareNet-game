// The island and its rules, without a picture. Two slopes of fourteen cells beside the crater, every number whole, every minute counted.

export type Side = 0 | 1;
/** Heights from the crater outward, left and right. 0 and below is sea. */
export type Land = [number[], number[]];
export const CELLS = 14, CAP = 40, BITE = 30, REST = 60, CARRY = 10;
export const START = [3, 2, 1, 0, -1, -1, -2, -2, -3, -3, -3, -4, -4, -4], DEEPER = START.map((h, i) => (i < 3 ? h : h - 2));
export const copy = (l: Land): Land => [[...l[0]], [...l[1]]];

// ───────── letting go ─────────
/** 1 a burp that runs to the lowest place, 2 a bubbling that needs a step of two, 3 a bang: a lump flies out to sea first. */
export type Kind = 1 | 2 | 3;
export const kindOf = (p: number): Kind => (p <= 8 ? 1 : p <= 24 ? 2 : 3);
export const shotAt = (p: number): number => Math.min(CELLS - 1, 5 + Math.floor((p - 25) / 2));
/** What happens: `shot` the cell where the lump lands, `falls` the cells where the blocks stop, in order. */
export interface Out { land: number[]; kind: Kind; shot: number; falls: number[] }
export function erupt(slope: number[], p: number): Out {
  const h = [...slope], kind = kindOf(p), falls: number[] = []; let left = p, shot = -1;
  if (kind === 3) { shot = shotAt(p); h[shot] += 4; h[shot - 1] += 1; if (shot < CELLS - 1) h[shot + 1] += 1; left = p - 24; h[0] = Math.max(1, h[0] - 4); h[1] = Math.max(1, h[1] - 2); }
  for (; left > 0; left--) { let i = 0; while (i < CELLS - 1 && h[i] - h[i + 1] >= kind) i++; h[i]++; falls.push(i); }
  return { land: h, kind: kind, shot: shot, falls: falls };
}
/** One block to the next cell; false when there is nothing to take. */
export const canCarry = (h: number[], i: number, to: number): boolean => h[i] >= 1 && to >= 0 && to < CELLS && Math.abs(i - to) === 1;

// ───────── who wants what ─────────
interface Want { len: number; ok: (h: number[], i: number) => boolean; lack: (h: number[], i: number) => [cell: number, by: number][] }
const level = (len: number, lo: number, hi: number, slack = 0): Want => ({
  len: len,
  ok: (h, i) => { for (let j = i; j < i + len; j++) if (h[j] < lo || h[j] > hi || Math.abs(h[j] - h[i]) > slack) return false; return true; },
  lack: (h, i) => { let best: [number, number][] = [], least = 1e9; for (let v = lo; v <= hi; v++) { const l: [number, number][] = [], u = Math.min(hi, v + slack); let n = 0; for (let j = i; j < i + len; j++) { const to = h[j] < v ? v : h[j] > u ? u : h[j]; if (to !== h[j]) { l.push([j, to - h[j]]); n += Math.abs(to - h[j]); } } if (n < least) { least = n; best = l; } } return best; },
});
const spot = (ok: Want['ok'], lack: Want['lack']): Want => ({ len: 1, ok: ok, lack: (h, i) => lack(h, i).filter((q) => q[1] !== 0) });
const up = (v: number): number => Math.max(0, v), last = CELLS - 1;
/** crab, seaweed granny, goat, hot-spring monkey, dock, painter, lighthouse, stargazer, sweet potatoes, terns, kite child, school, tea farmer, monk */
export const WANTS: Want[] = [
  level(2, 1, 2), level(3, 1, 2),
  spot((h, i) => i < last && h[i] >= 3 && h[i] - h[i + 1] >= 2, (h, i) => (i < last ? [[i, up(Math.max(3, h[i + 1] + 2) - h[i])]] : [[i, 99]])),
  spot((h, i) => i > 0 && i < last && h[i] >= 1 && h[i - 1] > h[i] && h[i + 1] > h[i], (h, i) => { if (i < 1 || i >= last) return [[i, 99]]; const v = Math.max(1, h[i]); return [[i, v - h[i]], [i - 1, up(v + 1 - h[i - 1])], [i + 1, up(v + 1 - h[i + 1])]]; }),
  spot((h, i) => i < last && h[i] >= 1 && h[i] <= 2 && h[i + 1] <= -1, (h, i) => (i < last ? [[i, up(1 - h[i]) - up(h[i] - 2)], [i + 1, -up(h[i + 1] + 1)]] : [[i, 99]])),
  spot((h, i) => i >= 2 && h[i] >= 1 && h[i - 1] <= 0, (h, i) => (i >= 2 ? [[i, up(1 - h[i])], [i - 1, -up(h[i - 1])]] : [[i, 99]])),
  spot((h, i) => i >= 6 && h[i] >= 3, (h, i) => (i >= 6 ? [[i, up(3 - h[i])]] : [[i, 99]])),
  spot((h, i) => h[i] >= 9, (h, i) => [[i, up(9 - h[i])]]),
  level(3, 2, 5),
  spot((h, i) => i < last && h[i] >= 4 && h[i] - h[i + 1] >= 3, (h, i) => (i < last ? [[i, up(Math.max(4, h[i + 1] + 3) - h[i])]] : [[i, 99]])),
  level(4, 1, 4, 1), level(3, 3, 8, 1),
  spot((h, i) => i < last && h[i] >= 6 && h[i] - h[i + 1] >= 1 && h[i] - h[i + 1] <= 2, (h, i) => { if (i >= last) return [[i, 99]]; const v = Math.max(6, h[i]), d = v - h[i + 1]; return [[i, v - h[i]], [i + 1, d < 1 ? d - 1 : d > 2 ? d - 2 : 0]]; }),
  spot((h, i) => h[i] >= 12, (h, i) => [[i, up(12 - h[i])]]),
];
export const GUESTS = WANTS.length;
/** How many of the older ones may wait on the boat while the `k`th moves in. */
export const spare = (k: number): number => (k < 5 ? 0 : k < 8 ? 1 : k < 11 ? 2 : 3);
/** A home is side * 14 + the cell nearest to the crater; -1 is the boat. */
export const sideOf = (home: number): Side => (home >= CELLS ? 1 : 0);
export const cellOf = (home: number): number => home % CELLS;
const maskOf = (g: number, home: number): number => ((1 << WANTS[g].len) - 1) << home;
export const homes = (l: Land, g: number): number[] => { const w = WANTS[g], out: number[] = []; for (const s of [0, 1]) for (let i = 0; i + w.len <= CELLS; i++) if (w.ok(l[s], i)) out.push(s * CELLS + i); return out; };
/** Everybody who may be seated is; those whose place still fits stay where they are if it can be done. `miss` people at most go without. */
function seat(l: Land, who: number[], was: number[], miss: number, must: number): number[] | null {
  const opt: { g: number; at: number[] }[] = []; let gone = 0;
  for (const g of who) { const at = homes(l, g), p = was[g]; if (!at.length) { if (g === must || ++gone > miss) return null; continue; } if (at.includes(p)) at.splice(0, 0, ...at.splice(at.indexOf(p), 1)); opt.push({ g: g, at: at }); }
  opt.sort((a, b) => a.at.length - b.at.length); const out: number[] = Array(GUESTS).fill(-1) as number[]; let steps = 0;
  const go = (k: number, full: number, lost: number): boolean => { if (k === opt.length) return true; if (++steps > 40000) return false; const { g, at } = opt[k]; for (const p of at) { const m = maskOf(g, p); if (m & full) continue; out[g] = p; if (go(k + 1, full | m, lost)) return true; } out[g] = -1; return lost < miss && g !== must && go(k + 1, full, lost + 1); };
  return go(0, 0, gone) ? out : null;
}
/** First all stay who can; then the fewest without a place. */
function best(l: Land, who: number[], was: number[], most: number, must: number): number[] | null {
  let full = 0; const quick = [...was], rest: number[] = [];
  for (const g of who) { const p = was[g]; if (p >= 0 && WANTS[g].ok(l[sideOf(p)], cellOf(p))) full |= maskOf(g, p); else { quick[g] = -1; rest.push(g); } }
  for (const g of rest) { const p = homes(l, g).filter((q) => !(maskOf(g, q) & full))[0]; if (p === undefined) break; quick[g] = p; full |= maskOf(g, p); }
  if (rest.every((g) => quick[g] >= 0)) return quick;
  for (let m = 0; m <= most; m++) { const r = seat(l, who, was, m, must); if (r) return r; }
  return null;
}
export interface Seats { homes: number[]; /** the one who came with the last boat has moved in */ came: boolean }
/** `who` lives here already, `guest` is waiting for the first time (-1: nobody). */
export function settle(l: Land, who: number[], guest: number, was: number[]): Seats {
  if (guest >= 0) { const r = best(l, [...who, guest], was, spare(who.length + 1), guest); if (r) return { homes: r, came: true }; }
  const r = best(l, who, was, GUESTS, -1); return { homes: r ?? was.map(() => -1), came: false };
}
/** The place where the least is missing, with what to add or take away. */
export function nearest(l: Land, g: number, taken: number[]): { home: number; lack: [cell: number, by: number][] } {
  let full = 0; taken.forEach((p, q) => { if (p >= 0 && q !== g) full |= maskOf(q, p); }); let out: { home: number; lack: [number, number][] } = { home: 0, lack: [] }, least = 1e9;
  for (const s of [0, 1]) for (let i = 0; i + WANTS[g].len <= CELLS; i++) { const k = WANTS[g].lack(l[s], i), n = k.reduce((a, q) => a + Math.abs(q[1]) * (q[1] < 0 ? 2.5 : 1), 0) + (maskOf(g, s * CELLS + i) & full ? 6 : 0) + i * 0.01; if (n < least) { least = n; out = { home: s * CELLS + i, lack: k }; } }
  return out;
}

// ───────── the sea ─────────
/** The outermost piece of empty land; the sea goes round every house. -1: nothing to nibble. */
export function bite(h: number[], s: number, taken: number[]): number {
  let full = 0; taken.forEach((p, g) => { if (p >= 0) full |= maskOf(g, p); });
  for (let i = CELLS - 1; i > 1; i--) if (h[i] >= 1 && !(full & (1 << (s * CELLS + i)))) return i;
  return -1;
}
/** Neighbours who do something together, when their houses are at most three cells apart. */
export const PAIRS: [number, number][] = [[13, 2], [5, 9], [1, 10], [0, 4], [3, 12], [6, 7], [8, 11], [1, 0], [2, 11], [4, 9], [12, 13], [3, 8]];
export function together(homesNow: number[], p: number): boolean {
  const [a, b] = PAIRS[p], x = homesNow[a], y = homesNow[b]; if (x < 0 || y < 0) return false;
  // Across the crater the two innermost cells are neighbours as well.
  const line = (home: number, k: number): number => (sideOf(home) ? cellOf(home) + k + 1 : -(cellOf(home) + k + 1)); let d = 99;
  for (let i = 0; i < WANTS[a].len; i++) for (let j = 0; j < WANTS[b].len; j++) d = Math.min(d, Math.abs(line(x, i) - line(y, j)));
  return d <= 3;
}
