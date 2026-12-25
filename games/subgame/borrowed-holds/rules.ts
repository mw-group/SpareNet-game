// Two climbers on one wall take turns. One hand moves, or one breath is taken. No picture, no clock in here.

export const WIDE = 4, REACH = 1.4, ROUNDS = 60;
export type Kind = 0 | 1 | 2 | 3; // jug, edge, pinch, sloper
export const EXTRA = [0, 2, 3, 4];
export interface Hold { x: number; y: number; kind: Kind; spin?: boolean; tape?: number; gone?: boolean; bell?: boolean }
export interface Wall { h: number; holds: Hold[]; roof: number }
export type Trick = 'match' | 'leg' | 'swing' | 'breath';
export const TRICKS: Trick[] = ['match', 'leg', 'swing', 'breath'];
export const LEARN: Partial<Record<number, Trick>> = { 3: 'match', 5: 'leg', 7: 'swing', 10: 'breath' };

export interface Rival { h: number; power: number; block: number; ahead: 1 | 2; miss: number; way?: 'jugs' | 'rest4' | 'kind' | 'strong' | 'careful' | 'rush' | 'cross' | 'deep' | 'mover'; tricks: Trick[] }
/** The practice wall, then twelve people. */
export const RIVALS: Rival[] = [
  { h: 5, power: 0, block: 0, ahead: 1, miss: 1, tricks: [] },
  { h: 5, power: 27, block: 0, ahead: 1, miss: 0.7, way: 'jugs', tricks: [] },
  { h: 6, power: 30, block: 0, ahead: 1, miss: 0.6, way: 'rest4', tricks: [] },
  { h: 6, power: 32, block: -0.5, ahead: 1, miss: 0.55, way: 'kind', tricks: ['match'] },
  { h: 7, power: 34, block: 1, ahead: 1, miss: 0.5, tricks: [] },
  { h: 7, power: 36, block: 0.4, ahead: 1, miss: 0.45, way: 'strong', tricks: ['leg'] },
  { h: 8, power: 39, block: 0.4, ahead: 1, miss: 0.4, way: 'careful', tricks: [] },
  { h: 8, power: 42, block: 0.2, ahead: 1, miss: 0.4, way: 'rush', tricks: ['swing'] },
  { h: 9, power: 43, block: 0.4, ahead: 1, miss: 0.38, way: 'cross', tricks: ['match'] },
  { h: 9, power: 45, block: 0.4, ahead: 1, miss: 0.36, way: 'deep', tricks: ['breath'] },
  { h: 10, power: 50, block: 0.6, ahead: 1, miss: 0.25, way: 'mover', tricks: ['leg'] },
  { h: 10, power: 52, block: 0.8, ahead: 2, miss: 0.24, tricks: ['match', 'leg', 'swing', 'breath'] },
];
export const POWER = (lv: number): number => 30 + 3 * lv;
export const TRAIN = (lv: number): number => 10 + 4 * lv;
export const PAY = (n: number, won: boolean): number => Math.round((6 + 2 * n) * (won ? 1 : 0.4));

/** A small generator of its own, so that a wall is the same for everybody. */
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const START = [[-1.55, -1], [1, 1.55]];
/** `n` is the number of the rival: later walls have slopers, spinning holds, tape and a roof. */
export function build(n: number, seed: number): Wall {
  const r = dice(seed * 7919 + n * 131), h = RIVALS[n].h, late = n > 4, holds: Hold[] = [...START[0], ...START[1]].map((x): Hold => ({ x, y: 0.8, kind: 0 })), lane = late ? 0.5 : 0.8;
  for (let y = 1.3; y < h - 0.35; y += 0.5) {
    if (n === 8 && Math.abs(y - 6.05) < 0.5) { if (Math.abs(y - 6.05) < 0.27) holds.push({ x: 0, y, kind: 0 }); continue; }
    const c = r() < 0.45 ? 4 : 3, w = (WIDE - 0.5) / c; for (let i = 0; i < c; i++) {
      let x = 0, yy = 0, ok = false; for (let k = 0; k < 14 && !ok; k++) { x = -WIDE / 2 + 0.25 + w * (i + 0.15 + 0.7 * r()); yy = y + (r() - 0.5) * 0.24; ok = holds.every((o) => Math.hypot(o.x - x, o.y - yy) >= 0.5); } if (!ok) continue;
      const u = r(), mid = Math.abs(x) < 0.5; let kind: Kind = late ? (u < 0.33 ? 0 : u < 0.66 ? 1 : u < 0.83 ? 2 : 3) : u < 0.5 ? 0 : u < 0.83 ? 1 : 2; if (mid) kind = r() < lane / 1.75 ? 0 : kind || 1; holds.push({ x: Math.round(x * 100) / 100, y: Math.round(yy * 100) / 100, kind });
    }
  }
  const free = holds.map((_, i) => i).filter((i) => i > 3 && !(n === 8 && holds[i].x === 0)); for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
  if (n >= 6) for (const i of free.splice(0, 2)) holds[i] = { ...holds[i], kind: 1, spin: true }; if (n >= 7) for (const i of free.splice(0, 2)) holds[i] = { ...holds[i], kind: 0, tape: 3 };
  holds.push({ x: 0, y: h, kind: 0, bell: true }); return { h, holds, roof: n >= 9 ? h - 1.5 : 99 };
}

export interface Climber { at: [number, number]; power: number; max: number; rested: number; tricks: Trick[]; used: Trick[]; slips: number; way?: Rival['way']; count: number }
export interface Move { hand: 0 | 1; to: number; cost: number; cross: boolean; warm: boolean; far: number }
export interface Game { wall: Wall; who: [Climber, Climber]; turn: 0 | 1; round: number; warm: [hold: number, by: number]; heavy: [number, number]; reach: [number, number]; won: -1 | 0 | 1; alone: boolean; /** A puzzle: the other one only hangs there. */ still?: boolean; mover: number }
export const climber = (side: 0 | 1, power: number, tricks: Trick[] = [], way?: Rival['way']): Climber => ({ at: side ? [2, 3] : [0, 1], power, max: power, rested: 0, tricks, used: [], slips: 0, way, count: 0 });
export const game = (wall: Wall, me: Climber, other: Climber, first: 0 | 1, alone = false): Game => ({ wall: { ...wall, holds: wall.holds.map((o) => ({ ...o })) }, who: [me, other], turn: first, round: 0, warm: [-1, -1], heavy: [0, 0], reach: [0, 0], won: -1, alone, mover: other.way === 'mover' ? 6 : 0 });
export const copy = (g: Game): Game => ({ ...g, wall: { ...g.wall, holds: g.wall.holds.map((o) => ({ ...o })) }, who: g.who.map((c) => ({ ...c, at: [...c.at], used: [...c.used] })) as [Climber, Climber], warm: [...g.warm], heavy: [...g.heavy], reach: [...g.reach] });
export const high = (g: Game, p: 0 | 1): number => Math.max(...g.who[p].at.map((i) => g.wall.holds[i].y));
const heldBy = (g: Game, p: 0 | 1, i: number): boolean => !(g.alone && p === 1) && g.who[p].at.includes(i);

/** What it costs `p` to put this hand there. */
export function price(g: Game, p: 0 | 1, hand: 0 | 1, to: number): Move {
  const c = g.who[p], o = g.wall.holds[to], f = g.wall.holds[c.at[hand ? 0 : 1]], far = Math.hypot(o.x - f.x, o.y - f.y), cross = hand ? o.x < f.x - 0.02 : o.x > f.x + 0.02, warm = g.warm[0] === to && g.warm[1] !== p;
  let cost = 2 + Math.max(0, far - 0.7) * 6 + (c.way === 'strong' && o.kind === 3 ? 2 : EXTRA[o.kind]) + (cross && c.way !== 'cross' ? 3 : 0) + (o.y > g.wall.roof ? 1 : 0) + g.heavy[p] + (g.reach[p] ? 3 : 0); if (warm) cost = Math.max(1, cost - 1.5); return { hand, to, cost: Math.round(cost * 2) / 2, cross, warm, far };
}
export function moves(g: Game, p: 0 | 1 = g.turn): Move[] {
  const c = g.who[p], q = p ? 0 : 1, out: Move[] = [], reach = REACH + g.reach[p]; for (const hand of [0, 1] as const) { const f = g.wall.holds[c.at[hand ? 0 : 1]]; g.wall.holds.forEach((o, i) => { if (o.gone || c.at[hand] === i || heldBy(g, q, i) || Math.abs(o.y - f.y) > reach || Math.hypot(o.x - f.x, o.y - f.y) > reach + 1e-6) return; if (c.at[hand ? 0 : 1] === i && !(o.kind === 0 && !o.bell && c.tricks.includes('match') && !c.used.includes('match'))) return; out.push(price(g, p, hand, i)); }); } return out;
}
export const breath = (g: Game, p: 0 | 1 = g.turn): number => { const c = g.who[p], b = c.at.every((i) => g.wall.holds[i].kind === 0) ? 9 : 5; return Math.min(c.max - c.power, (c.rested === 0 ? b : c.rested === 1 ? 2 : 0) + (c.way === 'deep' && c.rested < 2 ? 2 : 0)); };

const leave = (g: Game, i: number, p: 0 | 1): void => { const o = g.wall.holds[i]; if (g.who[0].at.includes(i) || g.who[1].at.includes(i)) return; if (o.tape === 0) o.gone = true; else g.warm = [i, p]; };
/** Down to two good holds below. They are never above where the hands were. */
function slip(g: Game, p: 0 | 1): void {
  const c = g.who[p], H = g.wall.holds, low = Math.min(H[c.at[0]].y, H[c.at[1]].y), old = [...c.at], free = (i: number): boolean => !H[i].gone && !H[i].bell && !heldBy(g, p ? 0 : 1, i); let best: [number, number] | null = null, v = -1e9;
  for (let a = 0; a < H.length; a++) for (let b = 0; b < H.length; b++) { if (a === b || !free(a) || !free(b) || H[a].x > H[b].x || H[a].y > low - 0.3 || H[b].y > low - 0.3 || Math.hypot(H[a].x - H[b].x, H[a].y - H[b].y) > REACH) continue; const s = H[a].y + H[b].y - 0.3 * Math.abs(H[a].x - H[c.at[0]].x) - (H[a].kind ? 4 : 0) - (H[b].kind ? 4 : 0); if (s > v) { v = s; best = [a, b]; } }
  if (best) c.at = best; c.power = Math.max(c.power, Math.round(c.max * 0.6)); c.rested = 0; c.slips++; for (const i of old) leave(g, i, p); g.warm = [-1, -1];
}
export type Told = { kind: 'move'; move: Move; slip: boolean } | { kind: 'rest'; got: number } | { kind: 'moved'; hold: number };
function next(g: Game, rnd: () => number): Told | null {
  g.heavy[g.turn] = 0; g.reach[g.turn] = 0; if (g.warm[1] === (g.turn ? 0 : 1)) g.warm = [-1, -1]; if (g.alone || g.still) { g.round++; if (g.round >= ROUNDS) g.won = 1; return null; } if (g.turn === 1) g.round++; g.turn = g.turn ? 0 : 1; if (g.round >= ROUNDS) { const d = high(g, 0) - high(g, 1); g.won = d >= 0 ? 0 : 1; }
  if (g.mover && g.turn === 0 && g.round > 0 && g.round % g.mover === 0) { const H = g.wall.holds, l = H.map((_, i) => i).filter((i) => i > 3 && !H[i].bell && !H[i].gone && !g.who[0].at.includes(i) && !g.who[1].at.includes(i) && H[i].y > Math.min(high(g, 0), high(g, 1)) - 0.5); for (let k = 0; k < 20 && l.length; k++) { const i = l[Math.floor(rnd() * l.length)], x = Math.max(-1.75, Math.min(1.75, H[i].x + (rnd() - 0.5) * 2)), y = H[i].y + (rnd() - 0.5) * 0.6; if (y > g.wall.h - 0.45 || Math.hypot(x - H[i].x, y - H[i].y) < 0.35 || H.some((o, j) => j !== i && !o.gone && Math.hypot(o.x - x, o.y - y) < 0.5)) continue; H[i].x = x; H[i].y = y; return { kind: 'moved', hold: i }; } } return null;
}
/** Plays a hand. When the strength is not enough the hand slides off. */
export function play(g: Game, m: Move, rnd: () => number): Told[] {
  const p = g.turn, c = g.who[p], from = c.at[m.hand], o = g.wall.holds[m.to], out: Told[] = [], fall = m.cost > c.power; if (c.at[m.hand ? 0 : 1] === m.to) c.used.push('match'); if (g.reach[p]) c.used.push('swing'); c.rested = 0; c.count++;
  if (fall) { out.push({ kind: 'move', move: m, slip: true }); slip(g, p); } else { c.power -= m.cost; c.at[m.hand] = m.to; if (o.tape) o.tape--; if (o.spin) o.kind = o.kind === 0 ? 1 : 0; leave(g, from, p); out.push({ kind: 'move', move: m, slip: false }); if (o.bell) { g.won = p; return out; } } const x = next(g, rnd); if (x) out.push(x); return out;
}
export function rest(g: Game, rnd: () => number, deep = false): Told[] { const p = g.turn, c = g.who[p]; let got = breath(g, p); if (deep) { got = Math.min(c.max - c.power, got * 2); c.used.push('breath'); } c.power += got; c.rested++; c.count++; const x = next(g, rnd), out: Told[] = [{ kind: 'rest', got }]; if (x) out.push(x); return out; }
/** The tricks that are said before the hand moves. */
export function leg(g: Game): void { const c = g.who[g.turn]; c.used.push('leg'); g.heavy[g.turn ? 0 : 1] = 2; }
export function swing(g: Game, on: boolean): void { g.reach[g.turn] = on ? 0.5 : 0; }
export const can = (g: Game, p: 0 | 1, t: Trick): boolean => g.who[p].tricks.includes(t) && !g.who[p].used.includes(t);

// ───────── How a rival thinks ─────────
/** The worth of a move for the one who makes it: height, strength, what comes after, and what it takes from the other. */
export function worth(g: Game, p: 0 | 1, m: Move, block: number, wants: number): number {
  const c = g.who[p], H = g.wall.holds, o = H[m.to]; if (o.bell) return m.cost <= c.power ? 1000 : -20; let v = 6 * (o.y - H[c.at[m.hand]].y) - 0.55 * m.cost; if (m.cost > c.power) v -= 14; const other = H[c.at[m.hand ? 0 : 1]]; if (o.y < other.y - 0.75) v -= 2;
  let n = 0; for (let i = 0; i < H.length; i++) { const k = H[i]; if (i !== m.to && !k.gone && k.y > o.y + 0.1 && Math.hypot(k.x - o.x, k.y - o.y) <= REACH && !heldBy(g, p ? 0 : 1, i)) n++; } v += 1.2 * Math.min(3, n); if (c.way === 'jugs' && o.kind === 0) v += 3; if (c.way === 'rush' && c.count < 6) v += 0.4 * m.cost; if (m.to === wants) v += 6 * block; return v;
}
export function wanted(g: Game, p: 0 | 1): number { let v = -1e9, to = -1; for (const m of moves(g, p)) { const w = worth(g, p, m, 0, -1); if (w > v) { v = w; to = m.to; } } return to; }
export interface Choice { move: Move | null; leg?: boolean; swing?: boolean; breath?: boolean }
export function think(g: Game, p: 0 | 1, how: { block: number; miss: number; ahead: 1 | 2 }, rnd: () => number): Choice {
  const c = g.who[p], q = p ? 0 : 1, l = moves(g, p), way = c.way, bell = l.find((m) => g.wall.holds[m.to].bell && m.cost <= c.power); if (bell) return { move: bell }; const deep = can(g, p, 'breath') && breath(g, p) >= 5 && c.max - c.power > 13; const sit = (): Choice => ({ move: null, breath: deep });
  if (way === 'rest4' && c.count % 4 === 3 && c.rested === 0 && c.power < c.max - 2) return sit(); const least = way === 'careful' ? 12 : 9; if (c.power < least && c.rested < (way === 'careful' ? 9 : 2) && breath(g, p) > 1 && (way === 'careful' || rnd() < 0.8)) return sit(); if (!l.length) return sit(); const safe = way === 'careful' ? l.filter((m) => m.cost <= c.power) : l; if (!safe.length) return sit();
  if (rnd() < how.miss) { const some = safe.filter((m) => m.cost <= c.power && g.wall.holds[m.to].y > g.wall.holds[c.at[m.hand]].y - 0.6); if (some.length) return { move: some[Math.floor(rnd() * some.length)] }; }
  const wants = g.alone ? -1 : wanted(g, q); let best = safe[0], v = -1e9; for (const m of safe) { let w = worth(g, p, m, how.block, wants); if (how.ahead === 2 && m.cost <= c.power) w += 0.5 * later(g, m, p); if (w > v) { v = w; best = m; } } if (v < 0 && breath(g, p) > 1 && c.rested < 2) return sit();
  if (can(g, p, 'swing') && c.power > 16) { const h = copy(g); h.reach[p] = 0.5; const f = moves(h, p).find((m) => h.wall.holds[m.to].bell && m.cost <= c.power); if (f) return { move: f, swing: true }; }
  return { move: best, leg: can(g, p, 'leg') && !g.alone && g.who[q].power < 8 };
}
function later(g: Game, m: Move, p: 0 | 1): number { const h = copy(g); h.turn = p; play(h, m, () => 0.5); if (h.won >= 0) return 20; const q = h.turn; let r: Move | null = null, v = -1e9; for (const k of moves(h, q)) { const w = worth(h, q, k, 0.3, -1); if (w > v) { v = w; r = k; } } if (r) play(h, r, () => 0.5); if (h.won >= 0) return h.won === p ? 20 : -30; let b = -4; for (const k of moves(h, p)) b = Math.max(b, worth(h, p, k, 0, -1)); return Math.min(20, b); }
export function act(g: Game, c: Choice, rnd: () => number): Told[] { if (c.leg) leg(g); if (c.swing) swing(g, true); return c.move ? play(g, c.move, rnd) : rest(g, rnd, c.breath); }

/** After a loss: at which of my turns another hold would have helped most. */
export interface Snap { g: Game; did: number }
export function better(snaps: Snap[]): { at: number; to: number } | null {
  let gap = 2, out: { at: number; to: number } | null = null; snaps.forEach((s, at) => { const q = wanted(s.g, 1); let best = -1e9, to = -1, mine = 0.55 * breath(s.g, 0) + (s.g.who[0].power < 9 ? 5 : 0); for (const m of moves(s.g, 0)) { if (m.cost > s.g.who[0].power) continue; const v = worth(s.g, 0, m, 0.6, q) + 0.5 * later(s.g, m, 0); if (v > best) { best = v; to = m.to; } if (m.to === s.did) mine = Math.max(mine, v); } if (to >= 0 && to !== s.did && best - mine > gap) { gap = best - mine; out = { at, to }; } }); return out;
}

// ───────── Walls of one's own ─────────
export const COLS = 15, ROWS = 18;
export const spotAt = (x: number, y: number): [number, number] => [-1.75 + x * 0.25, 1.25 + y * 0.25];
export function ownWall(l: [number, number, number][]): Wall { return { h: 6, roof: 99, holds: [...[...START[0], ...START[1]].map((x): Hold => ({ x, y: 0.8, kind: 0 })), ...l.map(([x, y, k]): Hold => { const [a, b] = spotAt(x, y); return { x: a, y: b, kind: k as Kind }; }), { x: 0, y: 6, kind: 0, bell: true }] }; }
const A = '0123456789abcdefghijklmnopqrstuvwxyz';
export function letters(l: [number, number, number][]): string { let sum = 7, out = ''; for (const [x, y, k] of l) { const n = (y * COLS + x) * 4 + k; sum = (sum * 31 + n) % 36; out += A[Math.floor(n / 36)] + A[n % 36]; } return out + A[sum]; }
export function read(s: string): [number, number, number][] | null { const t = s.trim().toLowerCase().replace(/[^0-9a-z]/g, ''); if (t.length < 3 || t.length % 2 === 0 || t.length > 33) return null; let sum = 7; const out: [number, number, number][] = []; for (let i = 0; i < t.length - 1; i += 2) { const n = A.indexOf(t[i]) * 36 + A.indexOf(t[i + 1]), k = n % 4, c = (n - k) / 4, y = Math.floor(c / COLS); if (y >= ROWS) return null; sum = (sum * 31 + n) % 36; out.push([c % COLS, y, k]); } return A[sum] === t[t.length - 1] ? out : null; }
