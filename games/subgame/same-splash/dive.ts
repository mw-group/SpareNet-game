// One Splash: the rules, without pictures. Two divers turn while they fall; held together they turn fast, open they turn slowly.
// Times are real seconds; the player sees everything at SLOW speed.
export const SLOW = 0.45;
/** Whole turns a second, tucked and open: 0 = Xiaomanzi, short and quick, 1 = An, tall and slow. */
export const SPIN: [number, number][] = [[2.9, 0.56], [2.5, 0.46]];
export const HEIGHTS = [3, 5, 7.5, 10] as const, AIR = [1.3, 1.5, 1.7, 1.9];
/** Degrees that cost one point: of one diver, and between the two. */
export const COST = [8, 11], STRAIGHT = 6, MEDAL = 9, STAMPS = 3;
/** A dive: which board (index of HEIGHTS), how many turns, how much it is worth. */
export interface Move { h: number; n: number; d: number }
export const MOVES: Move[] = [{ h: 0, n: 1.5, d: 1.6 }, { h: 1, n: 1.5, d: 1.7 }, { h: 0, n: 2.5, d: 2.1 }, { h: 1, n: 2.5, d: 2.2 }, { h: 2, n: 2.5, d: 2.4 }, { h: 3, n: 2.5, d: 2.5 }, { h: 2, n: 3.5, d: 2.9 }, { h: 3, n: 3.5, d: 3.1 }, { h: 3, n: 4.5, d: 3.6 }];
/** Which closed dive a dive leads to. */
export const NEXT: number[][] = [[3], [3], [3], [4], [6, 5], [7], [7], [8], []];
export const START = [0, 1, 2];
export type Rule = 'sum' | 'must' | 'two' | 'double' | 'lot';
export interface Meet { n: number; rule: Rule; line: number; pool: number }
const M = (rule: Rule, line: number, pool: number): Omit<Meet, 'n'> => ({ rule, line, pool });
export const MEETS: Meet[] = [M('sum', 25, 0), M('sum', 26.5, 0), M('sum', 28, 1), M('must', 29.5, 1), M('sum', 31, 2), M('sum', 32.5, 2), M('two', 23, 2), M('sum', 35.5, 3), M('sum', 37, 3), M('double', 50, 4), M('sum', 40, 3), M('sum', 42, 5), M('two', 29, 5), M('sum', 45, 6), M('lot', 43.5, 7), M('sum', 49, 7)].map((x, n) => ({ n, ...x }));
export const dives = (m: Meet): number => (m.rule === 'two' ? 2 : 3);
export const weight = (m: Meet, i: number): number => (m.rule === 'double' && i === 2 ? 2 : 1);

/** One diver in the air. */
export interface Body { turn: number; held: boolean; tucked: number }
export const fresh = (): Body => ({ turn: 0, held: false, tucked: 0 });
export function fall(b: Body, who: number, dt: number): void { b.turn += SPIN[who][b.held ? 0 : 1] * dt; if (b.held) b.tucked += dt; }
/** Degrees off a straight entry: less than 0 = opened too early, more = too late. */
export const off = (b: Body, m: Move): number => (b.turn - m.n) * 360;
/** Three marks out of ten: the short one, the tall one, the two together. */
export function marks(a: number, b: number): [number, number, number] { const f = (v: number, c: number): number => Math.round(Math.max(0, 10 - Math.abs(v) / c) * 10) / 10; return [f(a, COST[0]), f(b, COST[0]), f(a - b, COST[1])]; }
export const mean = (m: number[]): number => (m[0] + m[1] + m[2]) / 3;
export const worth = (m: number[], d: Move): number => Math.round(mean(m) * d.d * 10) / 10;
/** The moment to open for one who holds from the board on, and how many seconds (as seen) an error of so many degrees is. */
export const open = (who: number, m: Move): number => (m.n - AIR[m.h] * SPIN[who][1]) / (SPIN[who][0] - SPIN[who][1]);
export const late = (who: number, degrees: number): number => degrees / 360 / (SPIN[who][0] - SPIN[who][1]) / SLOW;
/** Whether these turns can be done from this board at all. */
export const possible = (h: number, n: number): boolean => open(1, { h, n, d: 0 }) < AIR[h] - 0.08 && open(0, { h, n, d: 0 }) > 0.12;
/** What a dive of one's own is worth: more turns and less time to spare count for more, going backwards a little. */
export const value = (h: number, n: number, back: boolean): number => { const k = MOVES.find((m) => m.h === h && m.n === n); return Math.round(((k ? k.d : 1 + n * 0.62 + (3 - h) * 0.12) + (back ? 0.2 : 0)) * 10) / 10; };
export interface Own { h: number; n: number; back: boolean }
const ABC = 'ACDEFGHJKLMNPRTUVWXY';
/** Three dives as a word to send to a friend, with a letter that shows a slip of the pen. */
export function code(l: Own[]): string { let v = 0; for (const o of l) v = v * 32 + o.h * 8 + (o.n - 1.5) * 2 + (o.back ? 1 : 0); let s = '', q = v; for (let i = 0; i < 4; i++) { s = ABC[q % 20] + s; q = Math.floor(q / 20); } let c = 0; for (const x of s) c = (c * 7 + ABC.indexOf(x) + 3) % 20; return s + ABC[c]; }
export function read(s: string): Own[] | null { s = s.trim().toUpperCase(); if (s.length !== 5 || [...s].some((x) => !ABC.includes(x))) return null; let v = 0; for (const x of s.slice(0, 4)) v = v * 20 + ABC.indexOf(x); const l: Own[] = []; for (let i = 0; i < 3; i++) { const o = v % 32; l.unshift({ h: o >> 3, n: 1.5 + ((o & 7) >> 1), back: !!(o & 1) }); v = Math.floor(v / 32); } return !v && code(l) === s && l.every((o) => possible(o.h, o.n)) ? l : null; }
