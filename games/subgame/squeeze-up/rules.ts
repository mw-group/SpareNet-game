// The rules without any picture. Little groups of birds land on the eaves; on a branch groups become one row. In the night
// everybody loses a little fat, the two ends of a row more. Who stands at the end is decided by joining and turning groups.

export type Sky = 'clear' | 'snow' | 'wind';
export interface Night { birds: number; sky: Sky; cool: number; end: number; owl: number; meal: number; event: '' | 'crack' | 'quarrel' | 'edge' | 'fall' | 'guest' }
/** `snow`: rows shorter than three lose one more each. Branches from the trunk: left 5, right above 8, right below 6. */
export const ROOM = [5, 8, 6], FULL = 12, BEGIN = 9, NEW = 8, KITCHEN = 6, NAMES = 14, GUEST = 14;
const S: Sky[] = []; { const w = 'ccc*' + 'ccwc' + 'wc*c' + 'cwcw' + 'c*c' + 'cwcwc' + '*ccwcw' + 'c*ccwcwc*c'; for (const c of w) S.push(c === '*' ? 'snow' : c === 'w' ? 'wind' : 'clear'); }
const END = [2, 2, 2, 2, 2, 2, 3, 2, 3, 2, 3, 3, 3, 4, 3, 4, 3, 3, 3, 3, 5, 4, 5, 4, 4, 4, 4, 5, 4, 5, 5, 5, 5, 5, 6, 5, 6, 5, 5, 5];
const flock = (n: number): number => (n < 5 ? 5 : n < 9 ? 6 : n < 13 ? 7 : n < 17 ? 8 : n < 21 ? 9 : n < 25 ? 10 : n < 29 ? 11 : 12);
export const EVENTS: Record<number, Night['event']> = { 12: 'crack', 19: 'quarrel', 26: 'edge', 34: 'fall', 38: 'guest' };
export const WINTERS = 3, NIGHTS = 40;
/** Night n (from 1) of winter w (0 to 2). */
export function night(w: number, n: number): Night {
  const owl = w === 1 ? (n >= 31 ? 6 : n >= 20 ? 7 : n >= 9 ? 8 : 99) : n >= 31 ? 7 : n >= 20 ? 8 : 99;
  return { birds: flock(n) + (w === 1 ? 2 : 0), sky: S[n - 1], cool: n >= 40 ? 4 : n >= 27 ? 3 : n >= 14 ? 2 : 1, end: END[n - 1] + (w === 2 ? 1 : 0), owl: owl, meal: n >= 31 ? 4 : 5, event: EVENTS[n] ?? '' };
}
/** A winter somebody made: 14 nights, sky as a wheel of seven. */
export interface Own { birds: number; sky: Sky[]; cool: number; end: number; owl: number }
export const ownNight = (o: Own, n: number): Night => { const sky = o.sky[(n - 1) % 7]; return { birds: o.birds, sky: sky, cool: o.cool, end: o.end + (sky === 'wind' ? 1 : 0), owl: o.owl, meal: 5, event: '' }; };
/** Room on each branch: snow breaks half of the one for six in the twelfth night, all of it in the thirty-fourth; next day it is propped up again. */
export const rooms = (w: Night): number[] => (w.event === 'crack' ? [5, 8, 3] : w.event === 'fall' ? [5, 8, 0] : ROOM);

export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; const next = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; for (let i = 0; i < 4; i++) next(); return next; }
/** The birds of tonight in groups of one to three; `lonely`: the second night one of them lands far off alone. */
export function land(ids: number[], rnd: () => number, n = 9): number[][] {
  const q = [...ids]; for (let i = q.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [q[i], q[j]] = [q[j], q[i]]; } if (n === 1 && q.length === 5) return [q.slice(0, 2), q.slice(2)]; if (n === 2 && q.length === 5) return [q.slice(0, 2), q.slice(2, 4), q.slice(4)];
  const out: number[][] = []; const least = Math.max(3, Math.ceil(q.length / 3)), most = Math.min(8, q.length); let want = Math.max(least, Math.min(most, Math.round(q.length / 1.9 + rnd() * 1.6 - 0.8))), at = 0;
  while (at < q.length) { const left = q.length - at, lo = Math.max(1, left - 3 * (want - 1)), hi = Math.max(lo, Math.min(3, left - (want - 1))), k = lo + Math.floor(rnd() * (hi - lo + 1)); out.push(q.slice(at, at + k)); at += k; want = Math.max(1, want - 1); } return out;
}
/** Where every group stands: `eaves` one by one, `rows[b]` the groups on branch b from left to right. A group is a list of birds, already turned. */
export interface Tree { eaves: number[][]; rows: number[][][] }
export const lines = (t: Tree): { row: number[]; branch: number }[] => [...t.rows.map((g, b) => ({ row: g.flat(), branch: b })).filter((r) => r.row.length), ...t.eaves.filter((g) => g.length).map((g) => ({ row: g, branch: -1 }))];
export const count = (g: number[][]): number => g.reduce((n, q) => n + q.length, 0);
/** Where a row that is too lively breaks: the part at the trunk is the shorter one. The trunk is left of branches 1 and 2, right of 0. */
export const breaks = (len: number, branch: number, owl: number): number => (len < owl ? 0 : branch === 0 ? Math.ceil(len / 2) : Math.floor(len / 2));
/** What everyone loses tonight. */
export function losses(t: Tree, w: Night, straw: boolean): Record<number, number> {
  const out: Record<number, number> = {};
  for (const { row, branch } of lines(t)) {
    const cut = breaks(row.length, branch, w.owl), parts = cut ? [row.slice(0, cut), row.slice(cut)] : [row]; for (const id of row) out[id] = w.cool + (cut ? 1 : 0) + (w.sky === 'snow' && row.length < 3 ? 1 : 0);
    parts.forEach((p, k) => { out[p[0]] += straw && branch === 1 && k === 0 ? 1 : w.end; out[p[p.length - 1]] += w.end; });
    if (w.event === 'quarrel') row.forEach((id, i) => { if (row[i + 1] !== undefined && id + row[i + 1] === 1) { out[id] += 2; out[row[i + 1]] += 2; } });
    if (w.event === 'edge') row.forEach((id, i) => { if (id === 3 && i > 0 && i < row.length - 1) out[id] += 3; });
  }
  return out;
}
/** The day before evening n: everyone finds something, the ball helps the two thinnest every third day. Kitchen birds start it with six. */
export function day(fat: number[], ids: number[], frozen: number[], w: Night, n: number, ball: boolean, rnd: () => number): void {
  for (const id of ids) fat[id] = Math.min(FULL, (frozen.includes(id) ? KITCHEN : fat[id]) + w.meal + Math.floor(rnd() * 3)); if (ball && n % 3 === 0) [...ids].sort((a, b) => fat[a] - fat[b]).slice(0, 2).forEach((id) => { fat[id] = Math.min(FULL, fat[id] + 2); });
}

// ───────── songs ─────────
export const BUDS = [16, 36, 62, 118, 190, 275, 325, 405, 525, 715, 850, 1060];
export const SHOP = [{ id: 'tags', cost: 14 }, { id: 'ball', cost: 30 }, { id: 'straw', cost: 90 }, { id: 'vane', cost: 60 }, { id: 'seeds', cost: 100 }, { id: 'glass', cost: 90 }, { id: 'stove', cost: 160 }] as const;
export const BOX = 15, FLOWER = [0, 4, 2], TABLE = 12;
export const budsOf = (songs: number): number => BUDS.filter((b) => songs >= b).length;

// ───────── people of habit ─────────
/** How sorry one would be: somebody in the kitchen, then somebody thin. */
const cost = (t: Tree, w: Night, fat: number[], straw: boolean): number => { const l = losses(t, w, straw); let c = 0; for (const id in l) { const f = fat[id] - l[id]; c += (f <= 0 ? 50 : 0) + 1 / Math.max(0.3, f) + (l[id] - w.cool) * 0.1; } return c; };
/** Shuffles the groups and fills one branch after the other, never so long that the owl comes. */
const ORDERS = [[1, 2, 0], [1, 0, 2], [2, 1, 0]];
const pack = (groups: number[][], room: number[], cap: number, turn: boolean, order: number[], rnd: () => number): Tree => { const q = groups.map((g) => (turn && rnd() < 0.5 ? [...g].reverse() : g)), t: Tree = { eaves: [], rows: [[], [], []] }; for (let i = q.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [q[i], q[j]] = [q[j], q[i]]; } for (const g of q) { const b = order.find((k) => count(t.rows[k]) + g.length <= Math.min(room[k], cap)); if (b === undefined) t.eaves.push(g); else t.rows[b].push(g); } return t; };
export type Way = 'good' | 'plain' | 'long' | 'none';
export function plan(way: Way, groups: number[][], w: Night, room: number[], fat: number[], straw: boolean, rnd: () => number): Tree {
  if (way === 'none') return { eaves: groups, rows: [[], [], []] }; const cap = w.owl - 1; if (way === 'long') return pack(groups, room, cap, false, ORDERS[0], rnd);
  let best: Tree | null = null, c = 1e9; for (let i = 0; i < (way === 'good' ? 600 : 12); i++) { const t = pack(groups, room, cap, way === 'good', ORDERS[way === 'good' ? i % 3 : 0], rnd), v = cost(t, w, fat, straw); if (v < c) { c = v; best = t; } } return best!;
}
/** A whole winter; how many slept in the kitchen, songs, and in which nights. */
export function winter(way: Way, wi: number, seed: number, o: { ball?: (n: number) => boolean; straw?: (n: number) => boolean; events?: boolean } = {}): { cold: number; songs: number; when: number[]; calm: number } {
  const rnd = dice(seed), fat = Array(15).fill(BEGIN) as number[]; let had = 0, cold = 0, songs = 0, calm = 0; const when: number[] = []; let froze: number[] = [];
  for (let n = 1; n <= NIGHTS; n++) { const w = night(wi, n); if (o.events === false) w.event = ''; for (let i = had; i < w.birds; i++) fat[i] = n === 1 ? BEGIN : NEW; had = w.birds; const ids = Array.from({ length: had }, (_, i) => i); day(fat, ids, froze, w, n, !!o.ball?.(n), rnd); const all = w.event === 'guest' ? [...ids, GUEST] : ids; fat[GUEST] = 5; const straw = !!o.straw?.(n), t = plan(way, land(all, rnd, n), w, rooms(w), fat, straw, rnd), l = losses(t, w, straw); froze = []; for (const id of all) { fat[id] -= l[id]; if (fat[id] <= 0) froze.push(id); } cold += froze.length; if (froze.length) when.push(n); else calm++; songs += all.length - froze.length; }
  return { cold: cold, songs: songs, when: when, calm: calm };
}
