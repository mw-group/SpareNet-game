// The rules: where one stands, how one throws, how much a throw may be off, who calls, what is crossed out, five lines. No picture here.
// A throw is one number, how far the swipe was from the right one, compared with how much this shot forgives.

export const SPOTS = [1, 0.92, 0.86, 0.8, 0.74, 0.67, 0.6, 0.52];
export const STYLES = ['plain', 'bank', 'leg', 'left', 'line', 'sit'] as const;
const EASE = [1, 0.92, 0.82, 0.72, 0.7, 0.6];
export const RAW = 0.6, TAUGHT = 1.12, LINES = 5;
/** What the neighbours teach: which style, what it costs, whom one must have beaten to be asked. */
export const LESSONS = [{ style: 2, cost: 60, after: 1 }, { style: 3, cost: 140, after: 2 }, { style: 4, cost: 250, after: 4 }, { style: 5, cost: 390, after: 7 }];
export interface Shot { spot: number; style: number }
export const code = (s: Shot): number => s.spot * 6 + s.style;
export const shotOf = (c: number): Shot => ({ spot: Math.floor(c / 6), style: c % 6 });
/** How much a shot forgives: one's own schooling, a fear (half, or seven tenths when well hidden), a favourite (a fifth more). */
export interface Hand { learned: boolean[]; fear: number; fearBy: number; best: number }
export const room = (s: Shot, h: Hand): number => SPOTS[s.spot] * EASE[s.style] * (s.style < 2 ? 1 : h.learned[s.style] ? TAUGHT : RAW) * (h.fear === s.style ? h.fearBy : 1) * (h.best === s.style ? 1.2 : 1);

export interface Rival { steady: number; fear: number; fearBy: number; best: number; wit: number }
const T: [number, string, string][] = [[1.21, 'line', 'bank'], [0.99, 'plain', 'left'], [0.9, 'bank', 'leg'], [1.01, 'leg', 'line'], [0.97, 'left', 'plain'], [0.96, 'sit', 'leg'], [0.91, 'leg', 'sit'], [0.91, 'line', 'left'], [0.88, 'left', 'bank'], [0.87, 'sit', 'line'], [0.82, 'leg', 'plain'], [0.81, 'line', 'sit'], [0.81, 'left', 'leg'], [0.78, 'sit', 'left'], [0.72, 'leg', 'plain'], [0.71, 'line', 'bank']];
export const RIVALS: Rival[] = T.map(([s, f, b], i) => ({ steady: s, fear: STYLES.indexOf(f as 'plain'), fearBy: i >= 12 ? 0.7 : 0.5, best: STYLES.indexOf(b as 'plain'), wit: 0.1 + (0.82 * i) / 15 }));
export const handOf = (r: Rival): Hand => ({ learned: [true, true, true, true, true, true], fear: r.fear, fearBy: r.fearBy, best: r.best });
export const prize = (n: number, won: boolean): number => { const all = 20 + 4 * (n + 1); return won ? all : Math.round(all / 2); };

export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; const next = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; for (let i = 0; i < 4; i++) next(); return next; }
export const bell = (rnd: () => number): number => { let s = 0; for (let i = 0; i < 12; i++) s += rnd(); return s - 6; };
/** The chance of a hand of this steadiness to be off by less than `free`. */
export function chance(free: number, steady: number): number { const z = free / steady / Math.SQRT2, t = 1 / (1 + 0.3275911 * z); return 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-z * z); }

/** One match. Side 0 and 1; the caller tries first, then the other has to copy. */
export interface Match { turn: 0 | 1; copying: Shot | null; lines: [number, number]; gone: boolean[]; marks: [number[], number[]]; over: boolean }
export const fresh = (first: 0 | 1): Match => ({ turn: first, copying: null, lines: [0, 0], gone: Array(48).fill(false) as boolean[], marks: [[], []], over: false });
/** Who has to throw now. */
export const thrower = (m: Match): 0 | 1 => (m.copying ? ((1 - m.turn) as 0 | 1) : m.turn);
/** Puts a finished throw into the match; everything that happens is here, and it is all another machine would need to be told. */
export function apply(m: Match, s: Shot, hit: boolean): 'made' | 'lost' | 'copied' | 'line' | 'end' {
  if (!m.copying) { if (hit) { m.copying = s; m.gone[code(s)] = true; return 'made'; } m.turn = (1 - m.turn) as 0 | 1; if (m.gone.every(Boolean)) m.over = true; return 'lost'; }
  const who = (1 - m.turn) as 0 | 1; m.copying = null; if (m.gone.every(Boolean)) m.over = true; if (hit) return 'copied'; m.lines[who]++; m.marks[who].push(code(s)); if (m.lines[who] >= LINES) { m.over = true; return 'end'; } return 'line';
}
/** Which shot somebody calls: with wit the one that is likely for oneself and unlikely for the other, else just one that feels good. */
export function call(m: Match, own: Hand, steady: number, other: Hand, otherSteady: number, wit: number, rnd: () => number): Shot {
  const open = m.gone.map((g, c) => (g ? -1 : c)).filter((c) => c >= 0), mine = open.map((c) => chance(room(shotOf(c), own), steady));
  if (rnd() < wit) { let best = open[0], top = -1; open.forEach((c, i) => { const v = mine[i] * (1 - chance(room(shotOf(c), other), otherSteady)) * (0.92 + 0.16 * rnd()); if (v > top) { top = v; best = c; } }); return shotOf(best); }
  const ok = open.filter((_c, i) => mine[i] > 0.45), from = ok.length ? ok : open; return shotOf(from[Math.floor(rnd() * from.length)]);
}
export interface Player { steady: number; wit: number }
export const PEOPLE: Record<'new' | 'plain' | 'good', Player> = { new: { steady: 0.82, wit: 0.2 }, plain: { steady: 0.68, wit: 0.55 }, good: { steady: 0.55, wit: 0.95 } };
export function play(p: Player, learned: boolean[], r: Rival, first: 0 | 1, rnd: () => number): { won: boolean; throws: number; marks: [number[], number[]] } {
  const m = fresh(first), hands: [Hand, Hand] = [{ learned: learned, fear: -1, fearBy: 1, best: -1 }, handOf(r)], st = [p.steady, r.steady]; let n = 0;
  while (!m.over && n < 400) { const w = thrower(m), s = m.copying ?? call(m, hands[w], st[w], hands[1 - w], st[1 - w], w ? r.wit : p.wit, rnd); n++; apply(m, s, Math.abs(bell(rnd)) * st[w] < room(s, hands[w])); }
  return { won: m.lines[0] < m.lines[1], throws: n, marks: m.marks };
}
