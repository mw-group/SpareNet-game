// Trading Sides: the whole of the rules, and players made of numbers. Nothing here draws or listens.
// A cell is row * 6 + column, row 0 at the bottom: the home of the blue army. The red army is the same, turned half round.
// Every step is one number: from * 36 + to; 2000 + cell gilds; 3000 + mine * 36 + cell digs; 4000 works overtime; -1 passes.
import { WEEKLY } from './weekly';

export const N = 6, CELLS = 36, PLIES = 42, SPELL = 6;
export type Kind = 1 | 2 | 3 | 4 | 5 | 6;
export const SOLDIER = 1, HORSE = 2, ELEPHANT = 3, TOWER = 4, COW = 5, CLOWN = 6;
export const PRICE = [0, 1, 3, 3, 4, 5, 0];
export type Gear = 'spade' | 'gilt' | 'extra';
export const GEAR: Gear[] = ['spade', 'gilt', 'extra'];
export const GEARPRICE: Record<Gear, number> = { spade: 15, gilt: 20, extra: 30 };

/** Two rows of the blue army, its mines, its stones; the other side is the same turned round. */
export interface Board { home: string; second: string; mines: number[]; stones: number[]; /** How far the opponent looks: always `deep`, and one farther this often. */ deep: number; more: number }
const at = (s: string): number => (s.charCodeAt(1) - 49) * N + s.charCodeAt(0) - 65;
const board = (home: string, second: string, mines: string, stones: string, deep: number, more: number): Board => ({ home, second, mines: mines.split(' ').map(at), stones: stones ? stones.split(' ').map(at) : [], deep, more });
/** S soldier, H horse, E elephant, T tower, C cow, J clown. */
export const BOARDS: Board[] = [
  board('.HJT..', '.SSS..', 'C3', '', 1, 0),
  board('THJSH.', 'SS..SS', 'C3', '', 1, 0.3),
  board('THJSH.', 'SS..SS', 'B3 D3', '', 1, 0.6),
  board('THJTH.', 'SS.S.S', 'C3', 'A3 D3', 1, 0.9),
  board('EHJTE.', 'SS.SS.', 'D3', '', 2, 0.1),
  board('TCJHE.', 'SS.SS.', 'E3', '', 2, 0.3),
  board('THJEC.', 'S.SS.S', 'C3', 'B3', 2, 0.5),
  board('THJEHC', 'SSSSS.', 'A3 E3', '', 2, 0.7),
];
/** The boards of the week, made and tried out beforehand by weekly.mjs. */
export const weekly = (i: number): Board => { const [h, s, m, r] = WEEKLY[(i * 37 + 11) % WEEKLY.length].split('|'); return board(h, s, m, r, 2, 0.3 + (i % 5) * 0.1); };
const LETTER: Record<string, number> = { '.': 0, S: 1, H: 2, E: 3, T: 4, C: 5, J: 6 };

/** Positive pieces are blue, negative red; 8 is added for one that is gilded. */
export interface Game { b: Int8Array; stone: Uint8Array; mines: number[]; ply: number; again: boolean; coins: [number, number]; /** Who leads the blue army in the first spell. */ first: 0 | 1; gear: [Gear | null, Gear | null]; used: [boolean, boolean]; log: number[] }
export function start(q: Board, first: 0 | 1, gear: Game['gear'] = [null, null], extra = 0): Game {
  const b = new Int8Array(CELLS), stone = new Uint8Array(CELLS);
  for (let c = 0; c < N; c++) { b[c] = LETTER[q.home[c]]; b[N + c] = LETTER[q.second[c]]; b[35 - c] = -LETTER[q.home[c]]; b[29 - c] = -LETTER[q.second[c]]; }
  for (let i = 0; i < 36; i++) if (Object.is(b[i], -0)) b[i] = 0;
  for (const i of q.stones) { stone[i] = 1; stone[35 - i] = 1; }
  return { b, stone, mines: [...q.mines, ...q.mines.map((i) => 35 - i)], ply: 0, again: false, coins: [extra, 0], first, gear: [...gear], used: [false, false], log: [] };
}
export const copy = (g: Game): Game => ({ ...g, b: g.b.slice(), mines: [...g.mines], coins: [...g.coins], gear: [...g.gear], used: [...g.used], log: [...g.log] });
/** 0 the blue army moves, 1 the red. */
export const side = (g: Game): 0 | 1 => (g.ply % 2) as 0 | 1;
export const spell = (ply: number): number => Math.min(6, Math.floor(ply / SPELL));
/** Who leads the army of this side. */
export const leader = (g: Game, s: 0 | 1, ply = g.ply): 0 | 1 => ((spell(ply) + g.first + s) % 2) as 0 | 1;
export const mover = (g: Game, ply = g.ply): 0 | 1 => leader(g, (ply % 2) as 0 | 1, ply);
export const round = (g: Game): number => Math.floor(g.ply / 2);
export const over = (g: Game): boolean => g.ply >= PLIES;
export const kind = (v: number): Kind => ((Math.abs(v) & 7) as Kind);
export const gilt = (v: number): boolean => Math.abs(v) > 7;
export const price = (v: number): number => PRICE[Math.abs(v) & 7] * (Math.abs(v) > 7 ? 2 : 1);

const STRAIGHT = [[1, 0], [-1, 0], [0, 1], [0, -1]], SLANT = [[1, 1], [1, -1], [-1, 1], [-1, -1]], LEAP = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]];
const RAYS: number[][][][] = [];
for (let k = 0; k < 7; k++) { RAYS.push([]); for (let i = 0; i < CELLS; i++) { const r = Math.floor(i / N), c = i % N, dirs = k === HORSE ? LEAP : k === ELEPHANT ? SLANT : k === CLOWN ? [...STRAIGHT, ...SLANT] : k ? STRAIGHT : [], far = k === ELEPHANT || k === TOWER ? 3 : 1, all: number[][] = []; for (const [a, d] of dirs) { const ray: number[] = []; for (let s = 1; s <= far; s++) { const y = r + a * s, x = c + d * s; if (y < 0 || x < 0 || y >= N || x >= N) break; ray.push(y * N + x); } if (ray.length) all.push(ray); } RAYS[k].push(all); } }
/** Where the piece on a cell may go. */
export function reach(g: Game, from: number): number[] {
  const v = g.b[from], k = Math.abs(v) & 7, out: number[] = []; if (!k) return out;
  for (const ray of RAYS[k][from]) for (const to of ray) { if (g.stone[to]) break; const o = g.b[to]; if (o === 0) { out.push(to); continue; } if ((o > 0) !== (v > 0) && k !== COW) out.push(to); break; }
  return out;
}
export function moves(g: Game): number[] {
  const s = side(g), take: number[] = [], go: number[] = [];
  for (let i = 0; i < CELLS; i++) { const v = g.b[i]; if (!v || (v > 0) !== (s === 0)) continue; for (const to of reach(g, i)) (g.b[to] ? take : go).push(i * 36 + to); }
  if (take.length > 1) take.sort((a, b) => price(g.b[b % 36]) - price(g.b[a % 36]));
  return take.length || go.length ? take.concat(go) : [-1];
}
export interface Done { player: 0 | 1; from: number; to: number; took: number; coins: number; /** Mines that paid: cell and to whom. */ paid: [number, 0 | 1][]; swap: boolean; over: boolean; act?: Gear }
/** One step, or one use of what a player brought. Changes the game. */
export function play(g: Game, m: number): Done {
  const p = mover(g), d: Done = { player: p, from: -1, to: -1, took: 0, coins: 0, paid: [], swap: false, over: false }; g.log.push(m);
  if (m >= 2000) { g.used[p] = true; if (m >= 4000) { g.again = true; d.act = 'extra'; } else if (m >= 3000) { const q = m - 3000; d.from = g.mines[Math.floor(q / 36)]; d.to = q % 36; g.mines[Math.floor(q / 36)] = d.to; d.act = 'spade'; } else { d.to = m - 2000; g.b[d.to] += g.b[d.to] > 0 ? 8 : -8; d.act = 'gilt'; } return d; }
  if (m >= 0) { const from = Math.floor(m / 36), to = m % 36, o = g.b[to]; d.from = from; d.to = to; if (o) { d.took = o; d.coins = price(o); g.coins[p] += d.coins; } g.b[to] = g.b[from]; g.b[from] = 0; }
  if (g.again) { g.again = false; return d; }
  if (g.ply % SPELL === 3) for (const c of g.mines) if (g.b[c]) { const w = leader(g, g.b[c] > 0 ? 0 : 1); g.coins[w]++; d.paid.push([c, w]); }
  g.ply++; d.swap = g.ply % SPELL === 0 && g.ply < PLIES; d.over = g.ply >= PLIES; return d;
}
/** What the brought thing can do now. */
export function acts(g: Game): number[] {
  const p = mover(g), k = g.gear[p]; if (!k || g.used[p] || g.again || over(g)) return [];
  if (k === 'extra') return [4000];
  if (k === 'gilt') return [...g.b.keys()].filter((i) => price(g.b[i]) > 0 && !gilt(g.b[i])).map((i) => 2000 + i);
  return g.mines.flatMap((c, i) => RAYS[SOLDIER][c].map((r) => r[0]).filter((to) => !g.stone[to] && !g.mines.includes(to)).map((to) => 3000 + i * 36 + to));
}

// ───────── Looking ahead ─────────
/** The gain of player 0 when both look `depth` steps ahead. Moves are made and taken back on the same board. */
function value(g: Game, depth: number, low: number, high: number): number {
  if (depth <= 0 || g.ply >= PLIES) return g.coins[0] - g.coins[1];
  const up = mover(g) === 0; let best = up ? -1e9 : 1e9;
  for (const m of moves(g)) {
    const v = step(g, m, depth, low, high);
    if (up) { if (v > best) best = v; if (best > low) low = best; } else { if (v < best) best = v; if (best < high) high = best; }
    if (low >= high) break;
  }
  return best;
}
function step(g: Game, m: number, depth: number, low: number, high: number): number {
  const { ply, again } = g, a = g.coins[0], b = g.coins[1], p = mover(g); let from = 0, to = 0, o = 0;
  if (m >= 0) { from = Math.floor(m / 36); to = m % 36; o = g.b[to]; if (o) g.coins[p] += price(o); g.b[to] = g.b[from]; g.b[from] = 0; }
  if (again) g.again = false; else { if (ply % SPELL === 3) for (const c of g.mines) if (g.b[c]) g.coins[leader(g, g.b[c] > 0 ? 0 : 1)]++; g.ply++; }
  const v = value(g, depth - 1, low, high);
  if (m >= 0) { g.b[from] = g.b[to]; g.b[to] = o; } g.ply = ply; g.again = again; g.coins[0] = a; g.coins[1] = b; return v;
}
/** Every step with what it is worth to the one who makes it. */
export function weigh(g: Game, depth: number): [number, number][] { const s = mover(g) === 0 ? 1 : -1; return moves(g).map((m) => [m, s * step(g, m, depth, -1e9, 1e9)] as [number, number]).sort((a, b) => b[1] - a[1]); }
/** The best step for one who looks so far; among equals one at random, with a liking for mines before they pay. */
export function think(g: Game, depth: number, rnd: () => number): [number, number] {
  const up = mover(g) === 0, s = up ? 1 : -1, near = g.ply % SPELL < 4; let best = -1e9, take = -1, low = -1e9;
  const list = moves(g).map((m) => [m, m >= 0 && near && g.mines.includes(m % 36) ? 0.35 : m >= 0 && near && g.mines.includes(Math.floor(m / 36)) ? -0.35 : 0] as [number, number]);
  for (const [m, like] of list) { const v = s * (up ? step(g, m, depth, low - 2, 1e9) : step(g, m, depth, -1e9, 2 - low)) + like + rnd() * 0.3; if (v > best) { best = v; take = m; low = best; } }
  return [take, best];
}
/** An opponent's or a made-up player's turn: maybe first its brought thing, then the step. */
export function answer(g: Game, deep: number, more: number, rnd: () => number): number {
  const d = deep + (rnd() < more ? 1 : 0), [m, v] = think(g, d, rnd), all = acts(g);
  if (all.length && deep >= 2) {
    const p = mover(g), late = g.ply > 30, least = g.gear[p] === 'spade' ? 0.8 : late ? 1.8 : 3.4; let best = v + least, use = 0;
    for (const a of all) { if (a < 3000 && price(g.b[a - 2000]) < 3) continue; const q = copy(g); play(q, a); const w = think(q, a >= 4000 ? Math.max(2, d) : d, () => 0)[1]; if (w > best) { best = w; use = a; } }
    if (use) return use;
  }
  return m;
}
/** The candy seller's way to end his first two spells: he leaves the dearest thing where the other can take it. */
export function gift(g: Game, rnd: () => number): number {
  let best = -1, take = think(g, 1, rnd)[0]; const me = mover(g);
  for (const m of moves(g)) { if (m < 0 || g.b[m % 36]) continue; const q = copy(g); play(q, m); let n = 0; for (let k = 0; k < 2 && !over(q); k++) { if (mover(q) !== me) { n = Math.max(0, ...moves(q).map((a) => (a >= 0 ? price(q.b[a % 36]) : 0))); break; } play(q, -1); } n += rnd() * 0.5; if (n > best) { best = n; take = m; } }
  return take;
}

// ───────── Looking back ─────────
export interface Back { ply: number; /** Place in the log. */ i: number; did: number; better: number; lost: number; line: number[] }
/** The third step before a change of sides that cost the most, and what would have been better. */
export function worst(q: Board, first: 0 | 1, gear: Game['gear'], extra: number, log: number[], who: 0 | 1): Back | null {
  const g = start(q, first, gear, extra); let out: Back | null = null;
  for (const [i, m] of log.entries()) {
    const n = g.ply % SPELL, last = n >= 4 && !g.again && m < 2000 && m >= 0 && mover(g) === who && g.ply < 36;
    if (last) { const all = weigh(g, 3), did = all.find((a) => a[0] === m), lost = all[0][1] - (did?.[1] ?? 0); if (lost > (out?.lost ?? 0.5)) out = { ply: g.ply, i, did: m, better: all[0][0], lost, line: log.slice(i, i + 4) }; }
    play(g, m);
  }
  return out;
}
/** The steps that brought a player the most, best last. */
export function peaks(q: Board, first: 0 | 1, gear: Game['gear'], extra: number, log: number[], who: 0 | 1): { i: number; m: number; coins: number }[] {
  const g = start(q, first, gear, extra), all: { i: number; m: number; coins: number }[] = []; for (const [i, m] of log.entries()) { const d = play(g, m); if (d.player === who && d.coins >= 1) all.push({ i, m, coins: d.coins }); } return all.sort((a, b) => b.coins - a.coins).slice(0, 3).sort((a, b) => a.coins - b.coins);
}
/** A game again from its steps. */
export function again(q: Board, first: 0 | 1, gear: Game['gear'], extra: number, log: number[], upto = log.length): Game { const g = start(q, first, gear, extra); for (let i = 0; i < upto; i++) play(g, log[i]); return g; }
export const dice = (seed: number): (() => number) => { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
