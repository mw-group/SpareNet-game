// Even Keel, the rules: nine columns on one deck, sixteen crates of two families, three waves. Whole numbers only, no picture knows about this file.
export const COLS = 9, MID = 4, HIGH = 3, LIMIT = 9;
/** 0 plain, 1 fine china, 2 hollow crate, 3 cork crate, 4 gold china */
export type Kind = 0 | 1 | 2 | 3 | 4;
export type Who = 0 | 1 | 2;
export interface Crate { who: Who; n: number; kind: Kind; /** the move it came aboard with, -1 = was there before */ by: number }
export const TRAY = [1, 1, 2, 2, 3, 3, 4, 5];
export const SPECIAL: { kind: Kind; n: number; price: number }[] = [{ kind: 1, n: 1, price: 100 }, { kind: 2, n: 4, price: 220 }, { kind: 3, n: 5, price: 420 }, { kind: 4, n: 2, price: 660 }];
/** Whose move it is, counted from the one who begins: one, then two and two, and one to close. */
export const ORDER: (0 | 1)[] = [0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0];
export type Deck = 'calm' | 'plain' | 'mast' | 'extra' | 'fog' | 'rapid';
export interface Ship { cols: Crate[][]; tray: [Crate[], Crate[]]; first: 0 | 1; step: number; waves: number[]; deck: Deck; /** money for cork that floated ashore */ shore: [number, number]; lost: [number, number] }
export type Move = { i: number; c: number };

export const far = (c: number): number => Math.abs(c - MID);
export const load = (k: Crate): number => (k.kind === 2 ? k.n - 1 : k.n);
export const priced = (k: Crate): number => (k.kind === 1 || k.kind === 4 ? k.n + 1 : k.n);
export const value = (k: Crate, c: number): number => priced(k) * (1 + far(c)) + far(c);
export const high = (s: Ship, c: number): number => (s.deck === 'mast' && c === MID ? 2 : HIGH);
export const turn = (s: Ship): 0 | 1 => (ORDER[Math.min(15, s.step)] ^ s.first) as 0 | 1;
export const full = (s: Ship): boolean => s.step >= 16;
export const free = (s: Ship, c: number): boolean => c >= 0 && c < COLS && s.cols[c].length < high(s, c);
export function tray(who: 0 | 1, kinds: Kind[]): Crate[] { const l: Crate[] = TRAY.map((n) => ({ who, n, kind: 0, by: -1 })); for (const k of kinds) { const q = SPECIAL.find((z) => z.kind === k); const at = q ? l.findIndex((z) => z.n === q.n && !z.kind) : -1; if (at >= 0) l[at].kind = k; } return l; }
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Three waves, one side after the other. Plus pushes the right side down. */
export function waves(deck: Deck, rnd: () => number): number[] { if (deck === 'calm') return []; const a = deck === 'rapid' ? 6 : 4, b = deck === 'rapid' ? 9 : 8, d = rnd() < 0.5 ? 1 : -1; return [d, -d, d].map((q) => q * (a + Math.floor(rnd() * (b - a + 1)))); }
export function ship(deck: Deck, mine: Kind[], theirs: Kind[], first: 0 | 1, w: number[]): Ship { const cols: Crate[][] = Array.from({ length: COLS }, () => []); if (deck === 'extra') for (const c of [1, 3, 5, 7]) cols[c].push({ who: 2, n: 1, kind: 0, by: -1 }); return { cols, tray: [tray(0, mine), tray(1, theirs)], first, step: 0, waves: w, deck, shore: [0, 0], lost: [0, 0] }; }
export const copy = (s: Ship): Ship => ({ ...s, cols: s.cols.map((c) => c.slice()), tray: [s.tray[0].slice(), s.tray[1].slice()], shore: [s.shore[0], s.shore[1]], lost: [s.lost[0], s.lost[1]] });
export function tilt(s: Ship): number { let t = 0; for (let c = 0; c < COLS; c++) for (const k of s.cols[c]) t += load(k) * (c - MID); return t; }
/** The column whose top crate slides next on that side, -1 = nothing there. */
export function edge(s: Ship, right: boolean): number { if (right) { for (let c = COLS - 1; c > MID; c--) if (s.cols[c].length) return c; } else for (let c = 0; c < MID; c++) if (s.cols[c].length) return c; return -1; }
export interface Slip { c: number; crate: Crate; /** the lean before it slid */ lean: number }
/** One crate goes over the side if the ship leans too far: the outermost and topmost of the low side. */
export function slip(s: Ship, wave = 0): Slip | null { const lean = tilt(s) + wave; if (Math.abs(lean) <= LIMIT) return null; const c = edge(s, lean > 0); if (c < 0) return null; const crate = s.cols[c].pop()!; if (crate.who < 2) { s.lost[crate.who as 0 | 1]++; if (crate.kind === 3) s.shore[crate.who as 0 | 1] += 5; } return { c, crate, lean }; }
export function settle(s: Ship, wave = 0): Slip[] { const out: Slip[] = []; for (;;) { const q = slip(s, wave); if (!q) return out; out.push(q); } }
export const legal = (s: Ship, m: Move): boolean => !full(s) && !!s.tray[turn(s)][m.i] && free(s, m.c);
/** Sets a crate down, says what slid. */
export function put(s: Ship, m: Move): Slip[] { const t = s.tray[turn(s)], k = { ...t[m.i], by: s.step }; t.splice(m.i, 1); s.cols[m.c].push(k); s.step++; return settle(s); }
export function money(s: Ship, who: 0 | 1): number { let m = s.shore[who]; for (let c = 0; c < COLS; c++) for (const k of s.cols[c]) if (k.who === who) m += value(k, c); return m; }
/** A wave comes, a wave has gone: both times the ship finds its lean again. */
export const sail = (s: Ship): void => { for (const w of s.waves) { settle(s, w); settle(s); } };

// ───────── The other family ─────────
/** miss = overlooks a move, noise = misjudges the money, deep = thinks of the next crate, sea = counts the waves (0..1), spite = how much your loss pleases them */
export interface Skill { miss: number; noise: number; deep: number; sea: number; spite: number }
export function skill(power: number): Skill { const k = (a: number, b: number): number => Math.max(0, Math.min(1, (power - a) / (b - a))), mix = (a: number, b: number, t: number): number => a + (b - a) * t; return { miss: power < 1140 ? mix(0.55, 0.15, k(1000, 1140)) : power < 1280 ? mix(0.15, 0.4, k(1140, 1280)) : mix(0.4, 0, k(1280, 1440)), noise: mix(14, 2, k(1000, 1200)) * (1 - k(1300, 1450)), deep: k(1140, 1280), sea: k(1240, 1440), spite: 1 }; }
function worth(s: Ship, who: 0 | 1, sea: boolean, spite: number): number {
  const a = money(s, who) - spite * money(s, (1 - who) as 0 | 1); if (!sea || !s.waves.length) return a; const known = s.deck === 'fog' ? s.waves.slice(0, 2) : s.waves; let same = true; const t = tilt(s); for (const w of known) if (Math.abs(t + w) > LIMIT) same = false; if (same) return a;
  const b = { ...s, cols: s.cols.map((c) => c.slice()), shore: [...s.shore] as [number, number], lost: [0, 0] as [number, number] }; for (const w of known) { settle(b, w); settle(b); } const p = s.step / 16; return a * (1 - p) + (money(b, who) - spite * money(b, (1 - who) as 0 | 1)) * p;
}
export function moves(s: Ship): Move[] { const l: Move[] = [], t = s.tray[turn(s)]; for (let i = 0; i < t.length; i++) { if (t.findIndex((k) => k.n === t[i].n && k.kind === t[i].kind) !== i) continue; for (let c = 0; c < COLS; c++) if (free(s, c)) l.push({ i, c }); } return l; }
/** A small habit each owner has besides his strength, in money. */
function habit(id: number, s: Ship, m: Move, k: Crate, a: Ship): number {
  const d = far(m.c); switch (id) { case 1: return d * 2; case 4: return d === 1 ? 3 : 0; case 8: return d < 2 ? -4 : 0; case 9: return m.c < MID ? s.cols[m.c].length * 2 + 1 : 0; case 10: return -Math.abs(tilt(a)) * 0.4; case 11: return k.n > 3 && s.step < 10 ? -6 : 0; case 12: return s.step < 6 ? -k.n * 1.5 : 0; case 14: return (s.lost[1] - a.lost[1]) * 4; default: return 0; }
}
export function think(s: Ship, k: Skill, rnd: () => number = Math.random, id = -1): Move {
  const who = turn(s), deep = rnd() < k.deep, sea = rnd() < k.sea, all = moves(s); let best = all[0], top = -1e9;
  for (const m of all) {
    if (all.length > 3 && rnd() < k.miss) continue; const a = copy(s); put(a, m); let v = worth(a, who, sea, k.spite);
    if (deep && !full(a)) { const next = turn(a); let w = -1e9; for (const q of moves(a)) { const b = copy(a); put(b, q); const x = worth(b, next, sea, 1); if (x > w) w = x; } v = v * 0.35 + (next === who ? w : -w) * 0.65; }
    v += (rnd() + rnd() + rnd() - 1.5) * k.noise * 2; if (id >= 0) v += habit(id, s, m, s.tray[who][m.i], a); if (v > top) { top = v; best = m; }
  }
  return best;
}
export interface Rival { pier: number; power: number }
export const DECKS: Deck[] = ['calm', 'plain', 'mast', 'plain', 'extra', 'fog', 'rapid', 'plain'];
export const RIVALS: Rival[] = [1000, 1050, 1100, 1140, 1180, 1210, 1240, 1270, 1300, 1330, 1350, 1370, 1390, 1410, 1430, 1450].map((power, i) => ({ pier: i >> 1, power }));
/** The wage of a trip: all of it for a win, 0.6 against someone beaten before, 0.4 for a loss. */
export const wage = (i: number, won: boolean, again: boolean): number => Math.round((40 + 5 * i) * (won ? (again ? 0.6 : 1) : 0.4));

// ───────── The last four crates ─────────
/** A deck with twelve crates aboard and your move: who wins if both play their best to the end? */
export function solve(s: Ship): number { if (full(s)) { sail(s); return Math.sign(money(s, 0) - money(s, 1)); } const me = turn(s) === 0; let best = me ? -1 : 1; for (const m of moves(s)) { const a = copy(s); put(a, m); const v = solve(a); if (me ? v > best : v < best) best = v; if (me ? best === 1 : best === -1) return best; } return best; }
export function puzzle(seed: number): Ship { const r = dice(seed), s = ship('plain', [], [], 0, waves('plain', r)), k = skill(1250); while (s.step < 12) put(s, think(s, k, r)); return s; }
