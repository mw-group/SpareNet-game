// The rules of Mind the Ladder: seven lanes, two ends, five kinds of things, sixteen jobs. No pictures, no engine.

/** g gate over lanes x and x+1, s gate for one at lane x, p pit over x and x+1, l lamp post at x, w barrows: 0 over the four left lanes, 1 over the four right ones. */
export type Kind = 'g' | 's' | 'p' | 'l' | 'w';
export interface Thing { k: Kind; x: number }
export interface Job { len: number; gap: number; list: Thing[]; /** The ladder changes its length before this thing. */ turn?: number; len2?: number }
export type Stand = [number, number];

export const LANES = 7, STEP = 0.17, SPARE = 3, LEAD = 3.2, DUO = 0.15;
const read = (t: string): Thing[] => t.split(' ').map((c) => ({ k: c[0] as Kind, x: Number(c[1]) }));
const job = (len: number, gap: number, t: string): Job => ({ len, gap, list: read(t) });

export const JOBS: Job[] = [
  job(4, 1.75, 'g4 g5 g2 g0 g0 g0 g2 g5 g4 g2 g3 g1 g2 g5'),
  job(4, 1.71, 'l5 l1 l4 g4 l3 l4 l5 g1 l5 g1 l3 l3 l5 g0 l1 g0'),
  job(4, 1.68, 'g0 l4 l3 l3 p2 p4 p3 g0 g0 g0 l2 p1 p3 p2 g1 l3 l2 g0'),
  job(5, 1.64, 'l1 g5 g5 g1 p3 p4 p3 l5 l2 g4 p3 g2 g5 g0 l2 g2 g3 l5 l4 p1'),
  job(5, 1.61, 'g2 l1 p1 g0 p3 g0 g2 p2 g2 l3 p2 l4 l3 g3 l4 p1 l5 g3 l4 p4 g1 p1'),
  job(4, 1.57, 'p1 p3 l2 g0 w1 p1 g4 l5 l5 p2 g0 w1 g4 p1 w0 p1 p3 g2 g4 p2 g5 g4 g1 p3'),
  job(3, 1.45, 's4 p4 w1 p1 p4 l5 w0 s2 s4 l5 s3 p4 s4 s6 l3 w0 s0 l5 s6 l3 s0 w1 w0 g1 g2 p4'),
  job(5, 1.44, 'w0 w0 p4 l2 l4 l3 p3 g0 p2 g5 g2 p4 g3 g3 p3 l2 g3 g0 w1 g0 p1 p2 p4 l1 g0 g2 p1 p4'),
  job(6, 1.38, 'w1 w0 g1 l1 w1 g3 w0 w1 w1 p2 g3 g0 p4 p4 l1 w1 w1 g3 g5 g0 l4 g2 p3 p1 g0 g2 p3 p4 w1 p4'),
  job(5, 1.35, 'l3 p1 w1 s6 l1 s1 g5 s0 l3 w1 s6 l4 l3 p2 g4 w1 g1 w1 w0 p1 l3 s1 p1 p2 l1 g0 p4 l2 w1 l4 l3 s3'),
  job(4, 1.38, 'g0 w0 l1 g4 p1 p2 l2 l3 g0 g2 g5 p2 l4 g5 l2 g2 g5 g0 p4 p2 g4 g0 g0 p4 l2 g5 g0 g4 p1 l3 g5 p2 p4 l3'),
  job(6, 1.3, 'l4 p3 g0 w1 p1 p4 g0 g5 p1 p3 g0 g3 p4 g0 w0 p2 g4 w0 g4 p4 l1 g2 g2 l5 g3 g4 l5 l4 g0 g4 g4 p1 w1 g4 l4 l4'),
  job(5, 1.29, 'p3 s0 l3 g2 s0 p4 l1 p4 l3 w1 p4 l3 p2 w1 w1 g1 p3 w0 s3 p2 s5 g4 p3 p1 w1 s5 g4 s4 l4 s1 w1 s2 l3 l4 g4 p4 g4 w1'),
  job(6, 1.22, 'w0 l1 g0 g3 p2 l5 l4 g5 w0 g4 w0 g0 w1 g5 l4 p2 l2 l2 w1 w0 p1 p4 l1 g5 l4 l3 p4 p4 w1 l5 g0 w0 p1 w0 p4 g2 g0 l3 g5 p4'),
  job(4, 1.24, 'w0 l2 g1 g5 p3 g2 g4 g0 w0 g1 g4 p3 l5 g4 w1 g5 g3 l5 w0 l2 g5 p3 g4 g3 g0 p4 g1 p3 g0 l3 g5 l1 p4 g4 g0 p4 g1 g1 g4 l5 g3 w0'),
  job(6, 1.14, 's2 l1 s2 g2 p2 l2 w1 p1 l1 w1 w1 w1 s3 g1 w1 w1 g1 s0 w1 s3 s3 s2 p3 l5 p3 s5 s0 w0 p2 l3 s1 p3 s5 w1 p1 l5 s1 s0 w0 l5 w1 g0 p3 l1'),
];

/** Whether both ends stand right when this thing arrives. */
export function fits(t: Thing, a: number, b: number): boolean {
  switch (t.k) {
    case 'g': return a >= t.x && b <= t.x + 1;
    case 's': return a === t.x && b === t.x;
    case 'p': return a < t.x && b > t.x + 1;
    case 'l': return a !== t.x && b !== t.x;
    default: return t.x ? b <= 2 : a >= 4;
  }
}
/** Lanes that are shut by it. */
export const shut = (t: Thing, i: number): boolean => (t.k === 'g' ? i < t.x || i > t.x + 1 : t.k === 's' ? i !== t.x : t.k === 'p' ? i === t.x || i === t.x + 1 : t.k === 'l' ? i === t.x : t.x ? i > 2 : i < 4);
/** Where the left and the right end may stand, as two lists of lanes; for a lamp post it depends on the other end, so both get all free lanes. */
export function lanes(t: Thing, len: number): [boolean[], boolean[]] {
  const A = Array<boolean>(LANES).fill(false), B = Array<boolean>(LANES).fill(false);
  for (const [a, b] of stands(t, len)) { A[a] = true; B[b] = true; }
  return [A, B];
}
export function stands(t: Thing, len: number): Stand[] {
  const out: Stand[] = [];
  for (let a = 0; a < LANES; a++) for (let b = a; b < LANES && b - a <= len; b++) if (fits(t, a, b)) out.push([a, b]);
  return out;
}
export const far = (p: Stand, q: Stand): number => Math.max(Math.abs(p[0] - q[0]), Math.abs(p[1] - q[1]));
/** The nearest right place, and among equally near ones the one that lies best for what comes next. */
export function near(t: Thing, len: number, from: Stand, next?: Thing, len2 = len): Stand {
  let best: Stand = from, least = 1e9;
  for (const p of stands(t, len)) {
    let c = far(from, p) + (Math.abs(p[0] - from[0]) + Math.abs(p[1] - from[1])) * 0.01;
    if (next) c = Math.max(c, 0.2 + Math.min(...stands(next, len2).map((q) => far(p, q)))) + c * 0.05;
    if (c < least) { least = c; best = p; }
  }
  return best;
}
export const lenAt = (j: Job, i: number): number => (j.turn !== undefined && i >= j.turn ? j.len2! : j.len);
export const first = (j: Job): Stand => [1, Math.min(6, 1 + j.len)];

// ───────── Neighbours ─────────
/** Who gets to know you after which job, and what this one clears away. */
export const HELPS: Kind[] = ['g', 'l', 'p', 'g', 'p', 'w', 'g', 'p', 'w', 'g', 'l', 'p', 'g', 'l', 'w'];
export const sort = (k: Kind): Kind => (k === 's' ? 'g' : k);
/** How many may be asked for job i; every failure in a row allows one more. */
export const seats = (i: number, lost = 0): number => (i < 2 ? 0 : Math.min(i, Math.floor(i / 2) + lost, 15));
/** How far one has to move for every thing of a street when standing well: the hardest ones are worth a neighbour. */
export function pulls(j: Job, off: number[] = []): number[] {
  const out = j.list.map(() => 0); let at = first(j), free = 1;
  j.list.forEach((t, i) => { if (off.includes(i)) { free++; return; } const n = near(t, lenAt(j, i), at, j.list[i + 1], lenAt(j, i + 1)); out[i] = (far(at, n) * STEP) / (j.gap * free); at = n; free = 1; });
  return out;
}
/** The things a careful person would have cleared. */
export function wise(j: Job, i: number, n: number): number[] {
  const left: Record<string, number> = {}; for (let k = 0; k < Math.min(i, 15); k++) left[HELPS[k]] = (left[HELPS[k]] ?? 0) + 1;
  const off: number[] = [];
  while (off.length < n) {
    const p = pulls(j, off); let best = -1;
    p.forEach((v, q) => { if (!off.includes(q) && (left[sort(j.list[q].k)] ?? 0) > 0 && (best < 0 || v > p[best])) best = q; });
    if (best < 0) break;
    left[sort(j.list[best].k)]--; off.push(best);
  }
  return off;
}

// ───────── Rush orders: seven beginnings and nine endings ─────────
export const HEADS = 7, TAILS = 9;
const dice = (seed: number) => (): number => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
function part(seed: number, len: number): Thing[] {
  const r = dice(seed), out: Thing[] = []; let at: Stand = [1, 1 + Math.min(5, len)];
  while (out.length < 20) {
    const v = r(), k: Kind = v < 0.36 ? 'g' : v < 0.42 ? 's' : v < 0.62 ? 'p' : v < 0.82 ? 'l' : 'w', x = k === 'g' ? Math.floor(r() * 6) : k === 's' ? Math.floor(r() * 7) : k === 'p' ? 1 + Math.floor(r() * 4) : k === 'l' ? 1 + Math.floor(r() * 5) : Math.floor(r() * 2), t = { k, x }, q = out[out.length - 1];
    if (q && q.k === k && q.x === x) continue;
    const n = near(t, len, at); if (far(at, n) > (out.length % 4 === 3 ? 4 : 3) || (k !== 'l' && far(at, n) < 1)) continue;
    out.push(t); at = n;
  }
  return out;
}
const HL = [4, 5, 3, 6, 4, 5, 6], TL = [5, 3, 6, 4, 6, 3, 5, 4, 3];
/** Rush order number n; the same for everybody. */
export function rush(n: number): Job {
  const h = n % HEADS, t = (n * 4 + Math.floor(n / 63)) % TAILS, len = HL[h], len2 = TL[t] === len ? (len === 3 ? 5 : len - 1) : TL[t];
  return { len, len2, turn: 20, gap: 1.2, list: [...part(101 + h * 17, len), ...part(901 + t * 31 + len2, len2)] };
}
export const RUSHES = 63;

// ───────── The pair on the street ─────────
export interface Run { a: number; b: number; /** Where they are going. */ ta: number; tb: number; i: number; t: number; hits: number; moved: number; spots: { i: number; at: Stand; was: Stand }[]; done: boolean; out: boolean; was: Stand }
/** Seconds from the start until every thing arrives. */
export function times(j: Job, slow = 0): number[] { return j.list.map((_, i) => LEAD + i * (j.gap + slow)); }
export const start = (j: Job): Run => { const [a, b] = first(j); return { a, b, ta: a, tb: b, i: 0, t: 0, hits: 0, moved: 0, spots: [], done: false, out: false, was: [a, b] }; };
/** Where the ends really go when the players want `wa` and `wb`; the end that was moved last gives way. */
export function settle(wa: number, wb: number, last: 0 | 1, len: number): Stand {
  const c = (v: number, l: number, h: number): number => Math.max(l, Math.min(h, v));
  wa = c(wa, 0, 6); wb = c(wb, 0, 6);
  return last ? [wa, c(wb, wa, Math.min(6, wa + len))] : [c(wa, Math.max(0, wb - len), wb), wb];
}
