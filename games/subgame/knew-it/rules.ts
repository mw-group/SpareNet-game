// The game itself, no drawing: a row of stones, and a slip of paper written before every stone. Whoever guesses the
// place gets the stone. Chance comes in from outside (`dice`), so that every evening can be looked at again.
//
// Side 1 is the player, side 2 the one across the table. The board is a list of places: 0 empty, 1, 2, 3 no place.

export type Side = 1 | 2;
export type Play = 'best' | 'inner' | 'turns' | 'shy' | 'second' | 'mirror' | 'cycle' | 'calm';
export type Guess = 'best' | 'middle' | 'near' | 'cross' | 'second' | 'cycle' | 'calm';
export interface Table { w: number; h: number; /** Places that are not there. */ holes: number[]; row: number; slips: number }
export interface Person { table: Table; play: Play; guess: Guess; /** How often he forgets his habits and simply thinks. */ real: number; /** How often a rank of his must be guessed before he leaves it. */ patience: number }
/** One stone: who set it, where, which rank the place had for him, whether it was written down. */
export interface Stone { by: Side; at: number; rank: number; hit: boolean; slips: number[] }
export interface Board { t: Table; c: number[]; turn: Side; log: Stone[]; won: 0 | Side; line: number[] }
/** What the two remember of each other through a whole sitting. */
export interface Mind { /** Ranks of the player's stones, the newest last. */ mine: number[]; /** How often each rank of the other was guessed. */ burnt: number[]; justHit: boolean; plays: number; guesses: number }
export const mind = (): Mind => ({ mine: [], burnt: [0, 0, 0, 0, 0, 0, 0, 0, 0], justHit: false, plays: 0, guesses: 0 });
export type Dice = () => number;

const LINES = new Map<string, number[][]>();
/** All rows of the wanted length that fit on the table. */
export function lines(t: Table): number[][] {
  const key = `${t.w},${t.h},${t.row},${t.holes}`, old = LINES.get(key); if (old) return old;
  const out: number[][] = []; for (let y = 0; y < t.h; y++) for (let x = 0; x < t.w; x++) for (const [dx, dy] of [[1, 0], [0, 1], [1, 1], [1, -1]]) { const l: number[] = []; for (let i = 0; i < t.row; i++) { const u = x + dx * i, v = y + dy * i; if (u < 0 || v < 0 || u >= t.w || v >= t.h || t.holes.includes(v * t.w + u)) break; l.push(v * t.w + u); } if (l.length === t.row) out.push(l); }
  LINES.set(key, out); return out;
}
export const empty = (t: Table, first: Side): Board => ({ t: t, c: Array.from({ length: t.w * t.h }, (_, i) => t.holes.includes(i) ? 3 : 0), turn: first, log: [], won: 0, line: [] });
const GAIN: Record<number, number[]> = { 3: [1, 6, 400], 4: [1, 5, 22, 400] };
/** What every free place is worth for `side`: his own rows, and nine tenths of what it spoils for the other. */
export function values(b: Board, side: Side): number[] {
  const gain = GAIN[b.t.row], v = b.c.map((c) => c ? -1 : 0), other = 3 - side;
  for (const l of lines(b.t)) { let a = 0, o = 0; for (const p of l) { if (b.c[p] === side) a++; else if (b.c[p] === other) o++; } if (a && o) continue; for (const p of l) if (!b.c[p]) { if (!o) v[p] += gain[a]; if (!a) v[p] += gain[o] * 0.9; } }
  return v;
}
/** The free places, best first; of two equal ones that nearer the middle. */
export function ranked(b: Board, side: Side): number[] {
  const v = values(b, side), { w, h } = b.t, far = (p: number): number => Math.hypot(p % w - (w - 1) / 2, Math.floor(p / w) - (h - 1) / 2); const out: number[] = []; b.c.forEach((c, p) => { if (!c) out.push(p); });
  return out.sort((p, q) => v[q] - v[p] || far(p) - far(q) || p - q);
}
/** Sets a stone; `slips` is what the other has written before. */
export function put(b: Board, at: number, slips: number[]): Board {
  const by = b.turn, hit = slips.includes(at), owner = (hit ? 3 - by : by) as Side, rank = ranked(b, by).indexOf(at) + 1, c = [...b.c]; c[at] = owner; const line = lines(b.t).find((l) => l.includes(at) && l.every((p) => c[p] === owner)) ?? [];
  return { t: b.t, c: c, turn: (3 - by) as Side, log: [...b.log, { by: by, at: at, rank: rank, hit: hit, slips: slips }], won: line.length ? owner : 0, line: line };
}
export const full = (b: Board): boolean => !b.c.includes(0);

// ───────── the calmest way: how a person without habits would do it ─────────

/** Chances over the best places, for the one who sets and the one who writes: both regret, again and again, what they did not do. */
export function calm(b: Board, side: Side): { at: number[]; set: number[]; write: number[] } {
  const mine = values(b, side), yours = values(b, (3 - side) as Side), at = ranked(b, side).slice(0, 8), n = at.length, a = at.map((p) => mine[p]), o = at.map((p) => yours[p]), r1 = new Array<number>(n).fill(0), r2 = [...r1], s1 = [...r1], s2 = [...r1], N = 160;
  const mix = (r: number[]): number[] => { let s = 0; for (const v of r) s += Math.max(0, v); return r.map((v) => s > 0 ? Math.max(0, v) / s : 1 / n); };
  for (let i = 0; i < N; i++) { const p = mix(r1), q = mix(r2); let e = 0; const u = a.map((v, j) => v * (1 - q[j]) - o[j] * q[j]); p.forEach((v, j) => { e += v * u[j]; }); for (let j = 0; j < n; j++) r1[j] += u[j] - e; let f = 0; const w = a.map((v, j) => p[j] * (v + o[j])); q.forEach((v, j) => { f += v * w[j]; }); for (let j = 0; j < n; j++) r2[j] += w[j] - f; if (i >= 20) for (let j = 0; j < n; j++) { s1[j] += p[j] / (N - 20); s2[j] += q[j] / (N - 20); } }
  return { at: at, set: s1, write: s2 };
}
const draw = (at: number[], chance: number[], r: number): number => { let s = 0; for (const c of chance) s += c; r *= s; for (let i = 0; i < at.length; i++) { r -= chance[i]; if (r <= 0) return at[i]; } return at[at.length - 1]; };
/** `n` different places, drawn by these chances. */
export function some(at: number[], chance: number[], n: number, dice: Dice): number[] { const out: number[] = [], c = [...chance]; while (out.length < Math.min(n, at.length)) { const p = draw(at, c.map((v) => v + 1e-6), dice()), i = at.indexOf(p); if (!out.includes(p)) out.push(p); c[i] = -1e-6; } return out; }

// ───────── habits ─────────

const lastOf = (b: Board, side: Side): number => { for (let i = b.log.length - 1; i >= 0; i--) if (b.log[i].by === side) return b.log[i].at; return -1; };
/** Where this habit sets the stone, before the memory comes in. */
export function habitSet(b: Board, who: Person, m: Mind): number {
  const all = ranked(b, 2), { w, h } = b.t, nth = (n: number): number => all[Math.min(n, all.length) - 1];
  switch (who.play) {
    case 'inner': return all.find((p) => p % w > 0 && p % w < w - 1 && p >= w && p < w * (h - 1)) ?? all[0];
    case 'turns': return nth(1 + m.plays % 2);
    case 'cycle': return nth(1 + m.plays % 3);
    case 'second': return nth(2);
    case 'shy': return nth(m.justHit ? 3 : 1);
    case 'mirror': { const l = lastOf(b, 1), q = l < 0 ? -1 : w * h - 1 - l; return q >= 0 && !b.c[q] ? q : all[0]; }
    default: return all[0];
  }
}
/** What this habit writes down. */
export function habitWrite(b: Board, who: Person, m: Mind): number[] {
  const all = ranked(b, 1), { w, h, slips } = b.t, l = lastOf(b, 1), x = l % w, y = Math.floor(l / w), nth = (n: number): number => all[Math.min(n, all.length) - 1], one = (p: number | undefined): number[] => [p ?? all[0]]; let out: number[];
  switch (who.guess) {
    case 'middle': out = one([...all].sort((p, q) => Math.hypot(p % w - (w - 1) / 2, Math.floor(p / w) - (h - 1) / 2) - Math.hypot(q % w - (w - 1) / 2, Math.floor(q / w) - (h - 1) / 2))[0]); break;
    case 'near': out = one(l < 0 ? undefined : all.find((p) => Math.abs(p % w - x) < 2 && Math.abs(Math.floor(p / w) - y) < 2)); break;
    case 'cross': out = one(l < 0 ? undefined : all.find((p) => p % w === x || Math.floor(p / w) === y)); break;
    case 'second': out = [nth(2)]; break;
    case 'cycle': out = [nth(1 + m.guesses % 3)]; break;
    default: out = [];
  }
  for (const p of all) { if (out.length >= Math.min(slips, all.length)) break; if (!out.includes(p)) out.push(p); }
  // Twice the same rank running: nobody overlooks that.
  const n = m.mine.length, r = m.mine[n - 1]; if (n > 1 && r === m.mine[n - 2] && r <= all.length && !out.includes(all[r - 1])) out[0] = all[r - 1];
  return out;
}
/** A rank that was guessed often enough is not used again as long as they sit here. */
export function dodge(b: Board, who: Person, m: Mind, at: number): number { const all = ranked(b, 2), r = all.indexOf(at) + 1; if (r > 8 || m.burnt[r] < who.patience) return at; let best = 1; for (let i = 1; i <= Math.min(5, all.length); i++) if (m.burnt[i] < m.burnt[best]) best = i; return all[Math.min(best, all.length) - 1]; }

export interface Answer { at: number; honest: boolean }
/** The other one sets a stone. */
export function sets(b: Board, who: Person, m: Mind, dice: Dice): Answer { if (who.play === 'calm' || dice() < who.real) { const c = calm(b, 2); return { at: dodge(b, who, m, draw(c.at, c.set, dice())), honest: true }; } return { at: dodge(b, who, m, habitSet(b, who, m)), honest: false }; }
/** The other one writes, always before the player has chosen. */
export function writes(b: Board, who: Person, m: Mind, dice: Dice): number[] {
  if (who.guess !== 'calm' && dice() >= who.real) return habitWrite(b, who, m);
  const c = calm(b, 1), all = ranked(b, 1), out = some(c.at, c.write, b.t.slips, dice), n = m.mine.length, r = m.mine[n - 1]; if (n > 1 && r === m.mine[n - 2] && r <= all.length && !out.includes(all[r - 1])) out[0] = all[r - 1]; return out;
}
/** What stays in the memory after a stone. */
export function learn(m: Mind, s: Stone): void { if (s.by === 1) { m.mine.push(s.rank); if (m.mine.length > 6) m.mine.shift(); m.guesses++; } else { m.plays++; m.justHit = s.hit; if (s.hit && s.rank < 9) m.burnt[s.rank]++; } }
/** The third clue: the slips are among these places, one more than there are slips. */
export function pair(b: Board, slips: number[], dice: Dice): number[] { const all = ranked(b, 1).slice(0, 5).filter((p) => !slips.includes(p)), out = [...slips]; if (all.length) out.push(all[Math.floor(dice() * all.length)]); return out.sort((p, q) => p - q); }
