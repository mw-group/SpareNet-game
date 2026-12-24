// Clothesline Yard: the rules, without a picture. Every line is a ring of ten pegs: 0 to 4 hang in front from left to
// right, 5 to 9 come back behind from right to left.

export const RING = 10, FRONT = 5, MOST = 5;
/** 0 is the white handkerchief that goes with everything, 1 to 8 are the socks. */
export const HANKY = 0;
export type Good = 'hanky' | 'basket' | 'soap' | 'lock' | 'twoway';
export const GOODS: Good[] = ['hanky', 'basket', 'soap', 'lock', 'twoway'];
export const PRICES: Record<Good, number> = { hanky: 70, basket: 150, soap: 230, lock: 300, twoway: 360 };
export type Who = 'tofu' | 'umbrella' | 'bath' | 'noodle' | 'dyer' | 'clock' | 'pigeon' | 'painter' | 'post' | 'grandma';
export const FOLK: Who[] = ['tofu', 'umbrella', 'bath', 'noodle', 'dyer', 'clock', 'pigeon', 'painter', 'post', 'grandma'];

export interface Lane { lines: number; kinds: number; goal: number; fine: number; dew?: boolean; wind?: number[]; near?: boolean }
const lane = (lines: number, kinds: number, goal: number, fine: number, more: Partial<Lane> = {}): Lane => ({ lines, kinds, goal, fine, ...more });
/** `fine` is points a pull for the flower. */
export const LANES: Lane[] = [
  lane(2, 5, 45, 150),
  lane(2, 6, 42, 110),
  lane(3, 6, 72, 260),
  lane(3, 6, 78, 260),
  lane(3, 7, 70, 200, { near: true }),
  lane(3, 7, 74, 200, { near: true }),
  lane(4, 7, 92, 300),
  lane(4, 8, 88, 250),
  lane(4, 8, 80, 225, { dew: true }),
  lane(4, 8, 84, 225, { dew: true }),
  lane(4, 8, 92, 260, { wind: [0] }),
  lane(4, 8, 94, 260, { wind: [0] }),
  lane(5, 8, 112, 330),
  lane(5, 8, 114, 330),
  lane(5, 8, 110, 310, { dew: true }),
  lane(5, 8, 114, 310, { dew: true }),
  lane(5, 8, 125, 390, { wind: [0, 4] }),
  lane(5, 8, 130, 390, { wind: [0, 4] }),
  lane(5, 8, 124, 380, { dew: true, wind: [0, 4] }),
  lane(5, 8, 128, 380, { dew: true, wind: [0, 4] }),
];
export const PULLS: Record<number, number> = { 2: 25, 3: 25, 4: 28, 5: 32 };
export const pay = (n: number, ok: boolean): number => { const v = 20 + 3 * (n + 1); return ok ? v : Math.floor(v / 2); };

/** All there is to know of a washing day; plain data, so it can be saved as it is. */
export interface Day {
  rings: number[][]; wet: boolean[][]; next: number[]; seed: number; kinds: number; hanky: number; wind: number[];
  left: number; pulled: number; pairs: number; score: number; most: number; locks: number; flips: number;
}
export interface Pair { line: number; col: number; a: number; b: number }
/** What happens at once: the pairs that fall, the pegs that only drip, what is hung up instead. */
export interface Wave { pairs: Pair[]; drips: Pair[]; fill: { line: number; col: number; kind: number }[]; wind: number[] }

export function roll(d: Day): number { d.seed = (Math.imul(d.seed, 1664525) + 1013904223) >>> 0; let h = d.seed; h = Math.imul(h ^ (h >>> 15), 2246822519); h = Math.imul(h ^ (h >>> 13), 3266489917); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
const draw = (d: Day): number => 1 + Math.floor(roll(d) * d.kinds);
/** What a line gets next. Three times in ten it is something its neighbours have and it lacks; by chance alone the lines
 *  would drift apart until nothing fitted any more. */
function wish(d: Day, line: number): number {
  if (roll(d) < d.hanky) return HANKY;
  if (roll(d) < 0.3) {
    const lack: number[] = [], of = (l: number, k: number): number => (d.rings[l] ? d.rings[l].filter((x) => x === k).length : 0);
    let all = 0; for (let k = 1; k <= d.kinds; k++) { const v = Math.max(0, of(line - 1, k) + of(line + 1, k) - of(line, k) * (d.rings[line - 1] && d.rings[line + 1] ? 2 : 1)); lack.push(v); all += v; }
    if (all) { let t = roll(d) * all; for (let k = 0; k < d.kinds; k++) { t -= lack[k]; if (t <= 0 && lack[k]) return k + 1; } }
  }
  return 1 + Math.floor(roll(d) * d.kinds);
}
function take(d: Day, line: number): number { const k = d.next[line]; d.next[line] = -1; return k; }
export const fit = (a: number, b: number): boolean => a === b || a === HANKY || b === HANKY;
/** Positive k: the front goes to the right. */
export const turned = <T>(r: T[], k: number): T[] => r.map((_, i) => r[(((i - k) % RING) + RING) % RING]);

export function begin(l: Lane, seed: number, own: Good[]): Day {
  const d: Day = { rings: [], wet: [], next: [], seed: seed >>> 0, kinds: l.kinds, hanky: own.includes('soap') ? 0.06 : own.includes('hanky') ? 0.03 : 0, wind: l.wind ?? [], left: PULLS[l.lines], pulled: 0, pairs: 0, score: 0, most: 0, locks: own.includes('lock') ? 3 : 0, flips: own.includes('twoway') ? 3 : 0 };
  const h = d.hanky; d.hanky = 0;
  for (let i = 0; i < l.lines; i++) {
    const r: number[] = []; for (let p = 0; p < RING; p++) { let k = draw(d); while (p < FRONT && i && fit(k, d.rings[i - 1][p])) k = draw(d); r.push(k); }
    d.rings.push(r); d.wet.push(Array.from({ length: RING }, (_, p) => !!l.dew && (p === (i * 3 + 1) % RING || p === (i * 3 + 6) % RING)));
  }
  // Three pairs that one step brings together.
  if (l.near) for (const c of [0, 2, 3]) { const k = d.rings[1][c]; if (!fit(k, d.rings[0][c + 1])) { d.rings[0][c] = k; if (fit(k, d.rings[1][c])) d.rings[0][c] = k; } }
  if (l.near) { const a = d.rings[1].slice(); for (let c = 1; c < 4; c++) d.rings[0][c + 1] = a[c]; for (let c = 0; c < FRONT; c++) while (fit(d.rings[0][c], d.rings[1][c])) { d.rings[0][c] = 1 + (d.rings[0][c] % l.kinds); } }
  d.hanky = h; d.next = d.rings.map((_, i) => wish(d, i));
  return d;
}
/** The very first lane: one step for the first pair, two for the second, then two at once. */
export function firstDay(own: Good[]): Day {
  const d = begin(LANES[0], 5, own);
  d.rings = [[4, 1, 2, 3, 2, 4, 3, 1, 4, 3], [3, 4, 1, 4, 1, 2, 1, 3, 2, 2]]; d.next = [3, 2];
  return d;
}

export function pairsOf(rings: number[][], lock = -1, stay?: Set<number>): Pair[] {
  const out: Pair[] = [], used = new Set<number>(stay);
  for (let l = 0; l + 1 < rings.length; l++) {
    if (l === lock || l + 1 === lock) continue;
    for (let c = 0; c < FRONT; c++) { const a = l * RING + c, b = a + RING; if (!used.has(a) && !used.has(b) && fit(rings[l][c], rings[l + 1][c])) { used.add(a); used.add(b); out.push({ line: l, col: c, a: rings[l][c], b: rings[l + 1][c] }); } }
  }
  return out;
}
/** Takes down all that goes together, hangs up new things, and again until nothing fits. */
function settle(d: Day, lock: number, waves: Wave[], stay: Set<number>, wind: number[]): number {
  let n = 0;
  for (let turn = 0; turn < 40; turn++) {
    const all = pairsOf(d.rings, lock, stay), w: Wave = { pairs: [], drips: [], fill: [], wind: turn ? [] : wind };
    for (const p of all) {
      if (d.wet[p.line][p.col] || d.wet[p.line + 1][p.col]) { d.wet[p.line][p.col] = d.wet[p.line + 1][p.col] = false; stay.add(p.line * RING + p.col); stay.add((p.line + 1) * RING + p.col); w.drips.push(p); } else w.pairs.push(p);
    }
    n += w.pairs.length;
    for (const [line, col] of w.pairs.flatMap((p) => [[p.line, p.col], [p.line + 1, p.col]]).sort((a, b) => a[0] - b[0] || a[1] - b[1])) { const kind = take(d, line); d.rings[line][col] = kind; d.next[line] = wish(d, line); w.fill.push({ line, col, kind }); }
    if (all.length || w.wind.length) waves.push(w);
    if (!all.length) break;
  }
  return n;
}
export const gusty = (d: Day): boolean => d.wind.length > 0 && d.pulled % 5 === 4;
/** One pull. Changes the day and tells what happened, one wave after the other. */
export function pull(d: Day, line: number, k: number, lock = -1): Wave[] {
  const waves: Wave[] = [], stay = new Set<number>(), blow = gusty(d);
  d.rings[line] = turned(d.rings[line], k); d.wet[line] = turned(d.wet[line], k);
  d.left--; d.pulled++;
  if (lock >= 0) d.locks--;
  let n = settle(d, lock, waves, stay, []);
  if (blow) { for (const l of d.wind) { d.rings[l] = turned(d.rings[l], 1); d.wet[l] = turned(d.wet[l], 1); } n += settle(d, lock, waves, new Set(), d.wind); }
  d.pairs += n; d.score += n * n * 10; d.most = Math.max(d.most, n);
  return waves;
}
/** Swaps a front thing with the one behind it. */
export function flip(d: Day, line: number, col: number): void { const r = d.rings[line], b = RING - 1 - col; [r[col], r[b]] = [r[b], r[col]]; d.flips--; }

/** How many pairs a pull brings at once, before anything new is hung up. */
export const sees = (d: Day, line: number, k: number): number => pairsOf(d.rings.map((r, i) => (i === line ? turned(r, k) : r))).length;
/** The pull that brings most now and leaves most for the next. */
export function best(d: Day, eye = 1, rnd: () => number = Math.random, far = true): { line: number; k: number } {
  let top = -1, out = { line: 0, k: 1 };
  for (let line = 0; line < d.rings.length; line++) for (let k = -5; k <= 5; k++) {
    if (!k || (eye < 1 && rnd() > eye)) continue;
    const rings = d.rings.map((r, i) => (i === line ? turned(r, k) : r)), p = pairsOf(rings);
    let v = p.length ** 2 * 10 + p.length * 4 - Math.abs(k) * 0.1;
    if (far) { const left = rings.map((r) => r.slice()); for (const q of p) { left[q.line][q.col] = -1 - q.col; left[q.line + 1][q.col] = -20 - q.col; } let m = 0; for (let l = 0; l < left.length; l++) for (let j = -5; j <= 5; j++) if (j) m = Math.max(m, pairsOf(left.map((r, i) => (i === l ? turned(r, j) : r))).length); v += m * m * 4; }
    if (v > top) { top = v; out = { line, k }; }
  }
  return out;
}
