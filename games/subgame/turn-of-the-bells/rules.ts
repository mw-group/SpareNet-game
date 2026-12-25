// The rules: every round each bell sounds once, and between two rounds the order changes by one of five cards. No picture, no clock here.

/** X cross, F the first stays, L the last stays, D dodge in front (the first two stay), E dodge at the back (the last two stay),
 *  C the change called by a person (the third stays), S and a digit a single pair, - nothing. */
export type Change = string;
export type Order = number[];
export const home = (n: number): Order => Array.from({ length: n }, (_, i) => i);
export const isHome = (o: Order): boolean => o.every((v, i) => v === i);
/** The pairs that trade places, by the place of their first bell. */
export function pairs(n: number, c: Change): number[] {
  if (c === '-') return []; if (c[0] === 'S') return [Number(c[1])]; const p: number[] = c === 'C' ? [0] : [], from = c === 'F' ? 1 : c === 'D' ? 2 : c === 'C' ? 3 : 0, to = c === 'L' ? n - 1 : c === 'E' ? n - 2 : n; for (let i = from; i + 1 < to; i += 2) p.push(i); return p;
}
export function next(o: Order, c: Change): Order { const b = [...o]; for (const i of pairs(o.length, c)) { b[i] = o[i + 1]; b[i + 1] = o[i]; } return b; }

export interface Stage { tower: number; n: number; span: number; rows: number; bell: number; seq: Change[]; calls?: number; stops?: number[]; fog?: [number, number]; follow?: number; heavy?: boolean; novice?: boolean; trade?: number }
const rep = (s: string[], k: number): string[] => Array.from({ length: k }, () => s).flat(), T = (s: string): Change[] => s.split(' ');
/** A lap with one kind of second change after another, then all of it as often as it takes to come home. */
const lap = (n: number, second: string, changes: number): Change[] => { const a = n % 2 ? 'L' : 'X', p = [...second].flatMap((c) => [a, c]); return rep(p, Math.ceil(changes / p.length)).slice(0, changes); };
const slow = (s: Change[], every: number): Change[] => s.flatMap((c, i) => ((i + 1) % every ? [c] : [c, '-']));
/** Out and back the same way. */
const back = (s: string): Change[] => { const a = T(s); return [...a, '-', ...[...a].reverse()]; };
export const STAGES: Stage[] = [
  { tower: 0, n: 4, span: 3.6, rows: 14, bell: 0, seq: slow(T('X F X X F X'), 1) }, { tower: 0, n: 4, span: 3.5, rows: 17, bell: 0, seq: slow(lap(4, 'F', 8), 2) }, { tower: 0, n: 4, span: 3.4, rows: 26, bell: 1, seq: lap(4, 'F', 24) },
  { tower: 1, n: 5, span: 3.9, rows: 20, bell: 0, seq: slow(lap(5, 'F', 10), 2) }, { tower: 1, n: 5, span: 3.8, rows: 24, bell: 2, seq: lap(5, 'F', 20) }, { tower: 1, n: 5, span: 3.6, rows: 33, bell: 1, seq: lap(5, 'F', 30), fog: [10, 22] },
  { tower: 2, n: 6, span: 4.2, rows: 27, bell: 2, seq: lap(6, 'F', 24), follow: 14 }, { tower: 2, n: 6, span: 4, rows: 39, bell: 1, seq: lap(6, 'FFD', 36) }, { tower: 2, n: 6, span: 3.8, rows: 36, bell: 3, seq: lap(6, 'FEDF', 32) }, { tower: 2, n: 6, span: 3.6, rows: 42, bell: 2, seq: lap(6, 'F', 41), calls: 3 },
  { tower: 3, n: 7, span: 4.2, rows: 36, bell: 5, seq: lap(7, 'F', 28), heavy: true }, { tower: 3, n: 7, span: 4, rows: 42, bell: 6, seq: ['S2', ...lap(7, 'FEDF', 32), 'S2', 'S4', '-', 'S4'], heavy: true }, { tower: 3, n: 7, span: 3.8, rows: 48, bell: 3, seq: lap(7, 'F', 47), calls: 3, heavy: true },
  { tower: 4, n: 8, span: 4.4, rows: 44, bell: 2, seq: [...lap(8, 'F', 32), ...back('X F X F')], heavy: true }, { tower: 4, n: 8, span: 4.2, rows: 50, bell: 3, seq: lap(8, 'DFF', 48), novice: true, heavy: true }, { tower: 4, n: 8, span: 4, rows: 56, bell: 1, seq: lap(8, 'F', 55), calls: 3, stops: [9, 22, 35, 46], heavy: true },
  { tower: 5, n: 8, span: 3.9, rows: 60, bell: 3, seq: [...lap(8, 'DEFF', 32), ...lap(8, 'F', 16), ...back('X F X')], trade: 30, heavy: true }, { tower: 5, n: 8, span: 3.8, rows: 64, bell: 2, seq: ['S1', ...lap(8, 'F', 48), 'S1', ...back('X F X D')], calls: 3, heavy: true, novice: true }];
export const LEAD = 2, LIMIT = 5, WINDOW = 0.11, WINDOW2 = 0.13, HEAVY = 0.25;
/** Everything called for with a card of the wall, before the person calls anything. */
export const slotTime = (s: { n: number; span: number }): number => s.span / (s.n + 0.5);

/** One evening's ringing, round after round. `at` is the round that sounds now; two rounds in the first order come first. */
export class Ringing {
  at = 0; order: Order; rows: Order[] = []; used: Change[] = []; called = 0; private i = 0; private want: '' | 'C' | '-' = ''; bell: number; held = 0;
  constructor(readonly s: Stage) { this.order = home(s.n); this.rows.push(this.order); this.bell = s.bell; }
  /** The change that comes after the round sounding now. */
  coming(ahead = 0): Change { let i = this.i, c: Change = '-'; for (let k = 0; k <= ahead; k++) { if (this.at + k + 1 < LEAD || this.done(i)) c = '-'; else c = this.s.seq[i++] ?? '-'; } return ahead === 0 && this.want ? this.want : c; }
  /** With calls the plain order goes on until everybody is home and all calls are used; then it stays. */
  private done(i: number): boolean { return this.s.calls !== undefined && this.s.seq.length > this.s.rows - 4 && this.called >= this.s.calls && isHome(this.order) && i > 0; }
  /** Somebody calls. Tells whether it is possible now. */
  call(c: 'C' | '-'): boolean { if (this.want || this.at + 1 < LEAD) return false; if (c === 'C') { if (this.called >= (this.s.calls ?? 0) || this.coming() !== 'F') return false; this.called++; } else { if (this.held >= (this.s.stops?.length ?? 0)) return false; this.held++; } this.want = c; return true; }
  step(): boolean { if (this.at + 1 >= this.s.rows) return false; const c = this.coming(); if (this.want !== '-' && !(this.at + 1 < LEAD) && !this.done(this.i)) this.i++; this.want = ''; this.order = next(this.order, c); this.used.push(c); this.rows.push(this.order); this.at++; return true; }
  place(bell = this.bell): number { return this.order.indexOf(bell); }
}
/** The rounds after which one should call so that all are home in time: at the end of each lap. */
export function plan(s: Stage): { C: number[]; stop: number[] } { const r = new Ringing(s), C: number[] = [], stop: number[] = []; let n = 0; const lapLen = 2 * s.n; for (;;) { if (s.stops && s.stops[stop.length] === r.at) { r.call('-'); stop.push(r.at); } else if (s.calls && C.length < s.calls && r.coming() === 'F') { n++; if (n % (lapLen / 2) === 0) { C.push(r.at); r.call('C'); } } if (!r.step()) break; } return { C: C, stop: stop }; }
export const prizeRow = 0.8, prizeEnd = (stage: number): number => 10 + 3 * (stage + 1);

export const GOODS = [{ id: 'string', cost: 40 }, { id: 'board', cost: 60 }, { id: 'nod', cost: 90 }, { id: 'glove', cost: 120 }, { id: 'dumb', cost: 160 }, { id: 'card', cost: 200 }, { id: 'tea', cost: 250 }, { id: 'bolt', cost: 300 }, { id: 'wedge', cost: 360 }, { id: 'vane', cost: 420 }] as const;

/** All orders of n bells, each once, neighbours only: the oldest way to do it. Returns the place that trades after each round; the last leads home. */
export function whole(n: number): number[] {
  const a = home(n), dir = a.map(() => -1), out: number[] = []; for (;;) { let k = -1, at = -1; for (let i = 0; i < n; i++) { const j = i + dir[a[i]]; if (j >= 0 && j < n && a[j] < a[i] && a[i] > k) { k = a[i]; at = i; } } if (k < 0) break; const j = at + dir[k]; out.push(Math.min(at, j)); [a[at], a[j]] = [a[j], a[at]]; for (let v = k + 1; v < n; v++) dir[v] *= -1; } out.push(0); return out;
}
/** A long peal is rung in parts of 120 rounds; a part begins where the last one ended. */
export function wholeStage(n: number, part: number): { stage: Stage; from: Order } { const all = whole(n).map((p) => 'S' + p); let o = home(n); for (const c of all.slice(0, part * 120)) o = next(o, c); return { stage: { tower: 5, n: n, span: n === 5 ? 3.9 : 4.1, rows: 121, bell: 1, seq: all.slice(part * 120, part * 120 + 120) }, from: o }; }
export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; const nx = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; for (let i = 0; i < 4; i++) nx(); return nx; }
/** The letter of the week from another town: a new row of the same cards that comes home. */
export function weekStage(week: number): Stage {
  const r = dice(week + 77), n = 5 + Math.floor(r() * 3), seq: Change[] = []; const second = ['F', 'D', 'E']; while (seq.length < 30) { const p: Change[] = []; const len = 2 + Math.floor(r() * 3); for (let i = 0; i < len; i++) p.push(n % 2 ? 'L' : 'X', second[Math.floor(r() * 3)]); if (r() < 0.4) p.push('S' + Math.floor(r() * (n - 1))); let o = home(n), k = 0; do { for (const c of p) o = next(o, c); k++; } while (!isHome(o) && k < 9); if (isHome(o) && k > 1 && p.length * k <= 40) for (let i = 0; i < k; i++) seq.push(...p); }
  return { tower: week % 6, n: n, span: 3.7 + 0.1 * (n - 5), rows: seq.length + 4, bell: 1 + Math.floor(r() * (n - 2)), seq: seq };
}
