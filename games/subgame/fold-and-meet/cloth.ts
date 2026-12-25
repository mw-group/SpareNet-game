// Fold and Meet: the rules and the computer players, without pictures. Every turn is one small piece of data (Turn),
// so the same rules could later run on two machines.
export const N = 6;
/** What a friend can do besides carrying: 0 nothing, 1 wins a tie, 2 +2 on the side that moves, 3 +1 when friends meet, 4 +2 on the side that lies, 5 leaves nothing behind. */
export type Kind = 0 | 1 | 2 | 3 | 4 | 5;
export interface Bug { n: number; kind: Kind }
export interface Cell { who: 0 | 1; n: number; kind: Kind }
export const TRAY = [1, 1, 2, 2, 3, 3, 4, 5];
/** Which friend a special one replaces, and its price in sugar. */
export const SPECIAL: { kind: Kind; n: number; price: number }[] = [{ kind: 1, n: 2, price: 60 }, { kind: 2, n: 2, price: 140 }, { kind: 3, n: 3, price: 230 }, { kind: 4, n: 3, price: 320 }, { kind: 5, n: 4, price: 420 }];
export type Ground = 'plain' | 'stain' | 'sun' | 'holes' | 'moss' | 'seam' | 'rain';
export interface Cloth {
  /** what is still in play: columns x0..x1, rows y0..y1 (row 0 is the lowest) */ x0: number; x1: number; y0: number; y1: number;
  at: (Cell | null)[]; /** 0 cloth, 1 stain, 2 moss, 3 hole */ ground: number[]; loose: number[];
  /** lines sewn shut: the column (axis 0) or row (axis 1) left of the line */ seam: [number, number]; folds: [number, number]; tray: [Bug[], Bug[]]; turn: 0 | 1; over: boolean; turns: number;
}
/** put: a friend from the tray (by index) into a cell. fold: axis 0 = a line that runs up and down; side 0 = the left or lower part turns over; w = how many rows of cells turn. pass: nothing can be done. */
export type Turn = { t: 'put'; i: number; c: number } | { t: 'fold'; axis: 0 | 1; side: 0 | 1; w: number } | { t: 'pass' };
export const cell = (x: number, y: number): number => y * N + x;
export function tray(kinds: Kind[]): Bug[] { const l: Bug[] = TRAY.map((n) => ({ n, kind: 0 })); for (const k of kinds) { const s = SPECIAL.find((q) => q.kind === k)!, b = l.find((q) => q.n === s.n && !q.kind); if (b) b.kind = k; } return l; }
export function lay(ground: Ground, mine: Kind[], theirs: Kind[], first: 0 | 1): Cloth {
  const g = new Array<number>(36).fill(0), loose = new Array<number>(36).fill(0), f = ground === 'rain' ? 2 : 3; if (ground === 'stain') g[cell(1, 3)] = g[cell(4, 3)] = 1; if (ground === 'sun') for (const c of [cell(2, 2), cell(3, 2), cell(2, 3), cell(3, 3)]) loose[c] = 1; if (ground === 'holes') for (const c of [0, 5, 30, 35]) g[c] = 3; if (ground === 'moss') for (let x = 0; x < N; x++) g[cell(x, 1)] = g[cell(x, 4)] = 2;
  return { x0: 0, x1: 5, y0: 0, y1: 5, at: new Array<Cell | null>(36).fill(null), ground: g, loose, seam: [ground === 'seam' ? 2 : -1, -1], folds: [f, f], tray: [tray(mine), tray(theirs)], turn: first, over: false, turns: 0 };
}
export const copy = (s: Cloth): Cloth => ({ ...s, at: s.at.slice(), ground: s.ground.slice(), loose: s.loose.slice(), folds: [s.folds[0], s.folds[1]], tray: [s.tray[0].slice(), s.tray[1].slice()] });
export const inside = (s: Cloth, c: number): boolean => { const x = c % N, y = (c - x) / N; return x >= s.x0 && x <= s.x1 && y >= s.y0 && y <= s.y1; };
export const free = (s: Cloth, c: number): boolean => inside(s, c) && !s.at[c] && s.ground[c] !== 1 && s.ground[c] !== 3;
export const size = (s: Cloth): number => (s.x1 - s.x0 + 1) * (s.y1 - s.y0 + 1);
export const crumbs = (s: Cloth, who: 0 | 1): number => s.at.reduce((a, c) => a + (c && c.who === who ? c.n : 0), 0);
const placed = (s: Cloth, who: 0 | 1): boolean => s.tray[who].length <= TRAY.length - 2;
export const mayFold = (s: Cloth): boolean => s.folds[s.turn] > 0 && placed(s, 0) && placed(s, 1);
/** The column or row left of the fold line. */
export const line = (s: Cloth, axis: 0 | 1, side: 0 | 1, w: number): number => (side ? (axis ? s.y1 : s.x1) - w : (axis ? s.y0 : s.x0) + w - 1);
export function foldable(s: Cloth, axis: 0 | 1, side: 0 | 1, w: number): boolean { const W = axis ? s.y1 - s.y0 + 1 : s.x1 - s.x0 + 1; return w >= 1 && w * 2 <= W && line(s, axis, side, w) !== s.seam[axis]; }
export function foldsOf(s: Cloth): Turn[] { const l: Turn[] = []; for (const axis of [0, 1] as const) for (const side of [0, 1] as const) for (let w = 1; w <= 3; w++) if (foldable(s, axis, side, w)) l.push({ t: 'fold', axis, side, w }); return l; }
/** Where a cell of the part that turns comes to lie. */
export function lands(s: Cloth, f: { axis: 0 | 1; side: 0 | 1; w: number }, c: number): number { const x = c % N, y = (c - x) / N, k = 2 * line(s, f.axis, f.side, f.w) + 1; return f.axis ? cell(x, k - y) : cell(k - x, y); }
export interface Meeting { from: number; to: number; a: Cell; b: Cell; /** who is left standing, null = all spilt */ left: Cell | null; /** 0 friends, 1 eaten, 2 spilt */ how: 0 | 1 | 2; umbrella: boolean }
/** Two friends in one cell: `a` came with the cloth that turned, `b` was lying there. */
export function meet(a: Cell, b: Cell, am: boolean, bm: boolean): Omit<Meeting, 'from' | 'to'> {
  if (a.who === b.who) { const big = b.n > a.n ? b : a, kind = big.kind || (big === a ? b.kind : a.kind); return { a, b, left: { who: a.who, n: a.n + b.n + (a.kind === 3 ? 1 : 0) + (b.kind === 3 ? 1 : 0), kind }, how: 0, umbrella: false }; }
  let p = a.n + (a.kind === 2 ? 2 : 0) - (am ? 1 : 0), q = b.n + (b.kind === 4 ? 2 : 0) - (bm ? 1 : 0); if (p === q) { if (a.kind === 1 && b.kind !== 1) p++; else if (b.kind === 1 && a.kind !== 1) q++; } if (p === q) return { a, b, left: null, how: 2, umbrella: false };
  const win = p > q ? a : b, lose = p > q ? b : a, um = lose.kind === 5; return { a, b, left: { ...win, n: win.n + (um ? 0 : lose.n) }, how: 1, umbrella: um };
}
export interface Folded { meets: Meeting[]; /** cells whose friend fell through a hole, back into the tray */ fell: { from: number; bug: Cell }[]; moved: { from: number; to: number }[] }
/** Folds in place and says what happened. */
export function fold(s: Cloth, f: { axis: 0 | 1; side: 0 | 1; w: number }): Folded {
  const out: Folded = { meets: [], fell: [], moved: [] }, k = line(s, f.axis, f.side, f.w), X0 = f.axis || f.side === 0 ? s.x0 : k + 1, X1 = f.axis || f.side ? s.x1 : k, Y0 = !f.axis || f.side === 0 ? s.y0 : k + 1, Y1 = !f.axis || f.side ? s.y1 : k;
  for (let y = Y0; y <= Y1; y++) for (let x = X0; x <= X1; x++) {
    const c = cell(x, y), to = lands(s, f, c), hole = s.ground[c] === 3, a = s.at[c], b = s.at[to]; if (a) { if (s.ground[to] === 3) { s.tray[a.who].push({ n: a.n, kind: a.kind }); out.fell.push({ from: c, bug: a }); } else if (b) { const m = meet(a, b, s.ground[c] === 2, s.ground[to] === 2); out.meets.push({ from: c, to, ...m }); s.at[to] = m.left; } else { s.at[to] = a; out.moved.push({ from: c, to }); } }
    if (s.loose[c]) s.loose[to] += s.loose[c]; s.at[c] = null; s.loose[c] = 0; if (!hole) s.ground[to] = 0; const z = s.at[to]; if (z && s.loose[to]) { s.at[to] = { ...z, n: z.n + s.loose[to] }; s.loose[to] = 0; }
  }
  if (f.axis) { if (f.side) s.y1 = k; else s.y0 = k + 1; } else if (f.side) s.x1 = k; else s.x0 = k + 1; return out;
}
const canPut = (s: Cloth, who: 0 | 1): boolean => { if (!s.tray[who].length) return false; for (let c = 0; c < 36; c++) if (free(s, c)) return true; return false; };
const canFold = (s: Cloth, who: 0 | 1): boolean => s.folds[who] > 0 && placed(s, 0) && placed(s, 1) && foldsOf(s).length > 0;
export const stuck = (s: Cloth, who: 0 | 1): boolean => !canPut(s, who) && !canFold(s, who);
/** Plays a turn in place. */
export function play(s: Cloth, t: Turn): Folded | null {
  const w = s.turn; let out: Folded | null = null; if (t.t === 'put') { const b = s.tray[w].splice(t.i, 1)[0]; s.at[t.c] = { who: w, n: b.n + s.loose[t.c], kind: b.kind }; s.loose[t.c] = 0; } else if (t.t === 'fold') { s.folds[w]--; out = fold(s, t); }
  s.turns++; s.turn = w ? 0 : 1; if (size(s) <= 4 || s.folds[0] + s.folds[1] === 0 || (stuck(s, 0) && stuck(s, 1)) || s.turns > 60) s.over = true; return out;
}
export const legal = (s: Cloth, t: Turn): boolean => !s.over && (t.t === 'pass' ? stuck(s, s.turn) : t.t === 'put' ? !!s.tray[s.turn][t.i] && free(s, t.c) : mayFold(s) && foldable(s, t.axis, t.side, t.w));

// ───────── The computer players ─────────
/** own: how often a fold of one's own is noticed; eye: how often a fold of the other one is noticed (0 = only looks at now); deep: thinks about the answer to its best turns; last: counts the last two folds to the end. */
export interface Skill { own: number; eye: number; noise: number; deep: number; last?: boolean }
const worthTray = (s: Cloth): number => { const f = s.folds[0] + s.folds[1]; return f >= 4 ? 0.92 : f === 3 ? 0.8 : f === 2 ? 0.6 : 0.3; };
function stand(s: Cloth, me: 0 | 1): number { let v = 0; for (const c of s.at) if (c) v += c.who === me ? c.n : -c.n; if (s.over) return v + (v > 0 ? 3 : v < 0 ? -3 : 0); const k = worthTray(s); for (const b of s.tray[me]) v += b.n * k; for (const b of s.tray[me ? 0 : 1]) v -= b.n * k; return v; }
/** The most `who` could win for himself by folding now. */
function threat(s: Cloth, who: 0 | 1, see: number, rnd: () => number, base: number): number { if (!see || s.over || s.folds[who] < 1) return 0; let best = 0; for (const f of foldsOf(s)) { if (see < 1 && rnd() > see) continue; const q = copy(s); fold(q, f as { axis: 0 | 1; side: 0 | 1; w: number }); q.folds[who]--; if (size(q) <= 4 || q.folds[0] + q.folds[1] === 0) q.over = true; best = Math.max(best, stand(q, who) - base); } return best; }
function options(s: Cloth, rnd: () => number, own: number): Turn[] {
  const l: Turn[] = [], done = new Set<string>(); if (mayFold(s)) for (const f of foldsOf(s)) if (rnd() < own) l.push(f); s.tray[s.turn].forEach((b, i) => { const k = b.n + '-' + b.kind; if (done.has(k)) return; done.add(k); for (let c = 0; c < 36; c++) if (free(s, c)) l.push({ t: 'put', i, c }); }); if (!l.length) { if (mayFold(s)) l.push(...foldsOf(s)); if (!l.length) l.push({ t: 'pass' }); } return l;
}
function judge(s: Cloth, t: Turn, me: 0 | 1, k: Skill, rnd: () => number): number { const q = copy(s); play(q, t); const v = stand(q, me); if (q.over) return v; const you = me ? 0 : 1, a = threat(q, you, k.eye, rnd, -v), b = k.eye ? threat(q, me, k.eye, rnd, v) : 0; return v - a * 0.95 + b * 0.35; }
/** The turn a player of this skill takes. */
export function think(s: Cloth, k: Skill, rnd: () => number = Math.random): Turn {
  const me = s.turn, l = options(s, rnd, k.own).map((t) => ({ t, v: judge(s, t, me, k, rnd) + rnd() * 0.02 + (rnd() - 0.5) * k.noise })).sort((a, b) => b.v - a.v), late = k.last && s.folds[0] + s.folds[1] <= 2, deep = late ? 14 : k.deep; if (!deep || l.length < 2) return l[0].t;
  let best = l[0].t, top = -1e9; const full = { ...k, eye: 1, own: 1, noise: 0, deep: 0 }; for (const { t, v } of l.slice(0, deep)) { const q = copy(s); play(q, t); let x: number; if (q.over) x = stand(q, me); else { const you = q.turn; let w = -1e9; for (const u of options(q, rnd, 1)) w = Math.max(w, judge(q, u, you, full, rnd)); x = -w; } x += v * 0.1; if (x > top) { top = x; best = t; } } return best;
}

// ───────── The road: nine cloths, two players each ─────────
export interface Rival { cloth: number; skill: Skill; kinds: Kind[] }
export const GROUNDS: Ground[] = ['plain', 'plain', 'stain', 'sun', 'holes', 'moss', 'seam', 'rain', 'plain'];
const S = (own: number, eye: number, noise: number, deep = 0, last = false): Skill => ({ own, eye, noise, deep, last });
export const RIVALS: Rival[] = [S(0.35, 0, 3), S(0.45, 0, 2.8), S(0.55, 0, 2.6), S(0.65, 0, 2.4), S(0.72, 0, 2.2), S(0.78, 0, 2), S(0.82, 0, 1.8), S(0.86, 0.04, 1.6), S(0.88, 0.08, 1.5), S(0.9, 0.12, 1.4), S(0.92, 0.15, 1.3), S(0.94, 0.18, 1.2), S(0.95, 0.2, 1.1), S(0.96, 0.22, 1), S(0.97, 0.26, 0.9), S(0.98, 0.3, 0.8), S(1, 0.32, 0.7), S(1, 0.36, 0.6, 0, true)].map((skill, i) => ({ cloth: Math.floor(i / 2), skill, kinds: ([[1], [3], [2], [4], [2, 3], [5]] as Kind[][])[i - 12] ?? [] }));
export const prize = (n: number, won: boolean, again: boolean): number => Math.round((30 + 4 * (n + 1)) * (won ? (again ? 0.6 : 1) : 0.4));

// ───────── One fold, one riddle ─────────
export interface Riddle { cloth: Cloth; goal: number; way: Turn[] }
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Two folds, and exactly `goal` crumbs of one's own must be left. Only one end of the cloth does it. */
export function riddle(seed: number, hard: number): Riddle {
  const rnd = dice(seed); for (;;) { const s = lay('plain', [], [], 0); s.tray = [[], []]; s.folds = [2, 0]; const n = 6 + hard * 2; for (let i = 0; i < n; i++) { let c = 0; do c = Math.floor(rnd() * 36); while (s.at[c]); s.at[c] = { who: (i % 2) as 0 | 1, n: 1 + Math.floor(rnd() * 5), kind: 0 }; }
    const ends = new Map<number, Map<string, Turn[]>>(); for (const f of foldsOf(s)) { const a = copy(s); fold(a, f as never); for (const g of foldsOf(a)) { const b = copy(a); fold(b, g as never); const m = crumbs(b, 0), key = b.at.map((c) => (c ? c.who + '' + c.n : '-')).join(''); if (!ends.has(m)) ends.set(m, new Map()); if (!ends.get(m)!.has(key)) ends.get(m)!.set(key, [f, g]); } }
    const good = [...ends].filter(([m, e]) => e.size === 1 && m > crumbs(s, 0)).sort((a, b) => b[0] - a[0]); if (good.length) return { cloth: s, goal: good[0][0], way: [...good[0][1].values()][0] }; }
}
