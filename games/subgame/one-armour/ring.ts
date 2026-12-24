// The rules without a picture: four friends in a ring, four pieces of armour, a foe whose list lies open. No chance anywhere.
// Friends 0 to 3 are Spring, Summer, Autumn, Winter; the neighbours of i are i-1 and i+1. Lives and blows are counted in HALF hearts.
export type Piece = 0 | 1 | 2 | 3;
export const SWORD = 0, SHIELD = 1, BOOTS = 2, HELM = 3, PIECES = ['sword', 'shield', 'boots', 'helm'] as const;
/** chop: the shield helps. sweep: boots are safe. pierce: the shield is useless. scare: shaky hands next turn, unless helmeted. sand: the sword misses without the helmet. hide: 3 less for the sword. mend: gets 4 back. rest: nothing. */
export type Kind = 'chop' | 'sweep' | 'pierce' | 'scare' | 'sand' | 'hide' | 'mend' | 'rest';
export interface Move { k: Kind; who: number[]; n: number }
export interface Gear { oil: number; hide: number; meal: number }
export interface Foe { life: number; list: Move[]; gear: Gear; least: number }
const m = (k: Kind, who = '', n = 0): Move => ({ k, who: [...who].map(Number), n }), g = (oil: number, hide: number, meal: number): Gear => ({ oil, hide, meal });
export const FOES: Foe[] = [
  { life: 17, gear: g(0, 0, 0), least: 5, list: [m('chop', '1', 6), m('chop', '0', 6), m('chop', '0', 6)] },
  { life: 19, gear: g(0, 0, 0), least: 5, list: [m('chop', '1', 6), m('chop', '3', 6), m('chop', '2', 6)] },
  { life: 18, gear: g(0, 0, 0), least: 5, list: [m('chop', '3', 6), m('sweep', '30', 4), m('chop', '3', 6)] },
  { life: 23, gear: g(0, 1, 1), least: 6, list: [m('chop', '0', 7), m('chop', '2', 7), m('sweep', '23', 5)] },
  { life: 33, gear: g(0, 1, 1), least: 9, list: [m('rest'), m('rest'), m('sweep', '12', 5), m('chop', '3', 7)] },
  { life: 26, gear: g(1, 1, 1), least: 6, list: [m('chop', '12', 5), m('chop', '3', 5), m('scare', '01', 2), m('chop', '1', 5)] },
  { life: 30, gear: g(1, 1, 2), least: 6, list: [m('chop', '01', 5), m('sweep', '30', 3), m('scare', '23', 2), m('scare', '01', 2)] },
  { life: 28, gear: g(1, 1, 2), least: 8, list: [m('mend', '', 4), m('scare', '12', 2), m('chop', '3', 5), m('chop', '3', 5)] },
  { life: 27, gear: g(1, 2, 2), least: 6, list: [m('chop', '3', 6), m('chop', '01', 6), m('chop', '3', 6), m('sweep', '30', 3)] },
  { life: 26, gear: g(1, 2, 2), least: 7, list: [m('scare', '30', 2), m('chop', '1', 5), m('hide', '2', 2), m('hide', '1', 2)] },
  { life: 40, gear: g(1, 2, 3), least: 8, list: [m('chop', '1', 6), m('chop', '3', 6), m('pierce', '2', 4), m('chop', '01', 6), m('pierce', '0', 4)] },
  { life: 42, gear: g(1, 2, 3), least: 9, list: [m('scare', '23', 2), m('pierce', '01', 4), m('scare', '30', 2), m('scare', '30', 2), m('scare', '01', 2)] },
  { life: 44, gear: g(2, 2, 3), least: 7, list: [m('sweep', '230', 3), m('chop', '23', 6), m('sweep', '230', 3), m('sand', '01', 3), m('sweep', '123', 3)] },
  { life: 38, gear: g(2, 2, 3), least: 6, list: [m('scare', '30', 2), m('pierce', '2', 4), m('sand', '23', 3), m('sand', '01', 3), m('pierce', '23', 4)] },
  { life: 43, gear: g(2, 2, 3), least: 7, list: [m('chop', '0', 7), m('hide', '0', 2), m('sweep', '230', 3), m('pierce', '23', 5), m('chop', '2', 7)] },
  { life: 38, gear: g(2, 3, 3), least: 8, list: [m('mend', '', 4), m('chop', '01', 7), m('chop', '2', 7), m('chop', '0', 7), m('mend', '', 4)] },
  { life: 64, gear: g(2, 3, 3), least: 10, list: [m('pierce', '12', 5), m('scare', '23', 2), m('rest'), m('scare', '23', 2), m('sweep', '013', 3), m('sweep', '013', 3)] },
  { life: 49, gear: g(2, 3, 4), least: 8, list: [m('scare', '12', 2), m('chop', '23', 7), m('hide', '3', 2), m('scare', '12', 2), m('chop', '01', 7), m('scare', '12', 2)] },
  { life: 54, gear: g(2, 3, 4), least: 8, list: [m('pierce', '0', 5), m('scare', '12', 2), m('scare', '01', 2), m('scare', '01', 2), m('sweep', '013', 3), m('pierce', '3', 5)] },
  { life: 54, gear: g(2, 3, 4), least: 9, list: [m('pierce', '23', 5), m('chop', '1', 7), m('sand', '12', 3), m('sand', '03', 3), m('sand', '12', 3), m('sweep', '123', 3)] },
];
export const PRICE: Record<keyof Gear, number[]> = { oil: [80, 190, 340], hide: [50, 110, 200], meal: [40, 80, 130, 200] };
export const heartsOf = (q: Gear): number => 16 + 2 * q.meal;
export interface State { turn: number; foe: number; /** Half hearts. */ life: number[]; /** Who holds each piece. */ at: number[]; shaky: boolean[] }
export const begin = (n: number, q: Gear): State => ({ turn: 0, foe: FOES[n].life, life: [0, 1, 2, 3].map(() => heartsOf(q)), at: [0, 1, 2, 3], shaky: [false, false, false, false] });
export const moveOf = (n: number, turn: number): Move => FOES[n].list[turn % FOES[n].list.length];
const load = (at: number[], who: number): number => at.reduce((c, w) => c + (w === who ? 1 : 0), 0);
/** Whether piece p can go one step to that friend. */
export const canPass = (at: number[], shaky: boolean[], p: number, to: number): boolean => { const d = (to - at[p] + 4) % 4; return (d === 1 || d === 3) && !shaky[at[p]] && load(at, to) < 2; };
export function blow(n: number, q: Gear, s: State): number { const k = moveOf(n, s.turn).k, w = s.at[SWORD]; if (k === 'sand' && s.at[HELM] !== w) return 0; return Math.max(0, 3 + q.oil + (s.at[BOOTS] === w ? (q.oil >= 2 ? 2 : 1) : 0) - (k === 'hide' ? 3 : 0)); }
/** Half hearts friend i loses to this move. */
export function hurt(v: Move, q: Gear, at: number[], i: number): number { if (!v.who.includes(i)) return 0; if (v.k === 'sweep' && at[BOOTS] === i) return 0; return Math.max(0, 2 * v.n - (at[HELM] === i ? 2 : 0) - (v.k !== 'pierce' && at[SHIELD] === i ? 6 + 3 * q.hide : 0)); }
/** One turn: the sword strikes, then the foe does what stands on its list. Returns a new state; the foe is beaten when its life is 0. */
export function act(n: number, q: Gear, s: State): State {
  const v = moveOf(n, s.turn), foe = Math.max(0, s.foe - blow(n, q, s)), o: State = { turn: s.turn + 1, foe, life: [...s.life], at: [...s.at], shaky: [false, false, false, false] }; if (foe === 0) return o;
  if (v.k === 'mend') o.foe = Math.min(FOES[n].life, foe + v.n); for (const i of v.who) { o.life[i] = Math.max(0, o.life[i] - hurt(v, q, s.at, i)); if (v.k === 'scare' && s.at[HELM] !== i) o.shaky[i] = true; } return o;
}
export const lost = (s: State): boolean => s.life.some((v) => v <= 0);
export type Pass = [piece: number, to: number];
/** Every way the pieces can lie after at most two passes, with the shortest way there. */
export function ways(at: number[], shaky: boolean[]): { at: number[]; how: Pass[] }[] {
  const seen = new Map<number, { at: number[]; how: Pass[] }>(), key = (a: number[]): number => a[0] + 4 * a[1] + 16 * a[2] + 64 * a[3]; let edge = [{ at, how: [] as Pass[] }]; seen.set(key(at), edge[0]);
  for (let d = 0; d < 2; d++) { const nx: typeof edge = []; for (const e of edge) for (let p = 0; p < 4; p++) for (const to of [(e.at[p] + 1) % 4, (e.at[p] + 3) % 4]) if (canPass(e.at, shaky, p, to)) { const a = [...e.at]; a[p] = to; if (!seen.has(key(a))) { const o = { at: a, how: [...e.how, [p, to] as Pass] }; seen.set(key(a), o); nx.push(o); } } edge = nx; } return [...seen.values()];
}
/** The fewest turns from this state, and the passes of the way; null when it cannot be won within `max` turns. Tries everything, leaving out only what is worse in every respect. */
export function solve(n: number, q: Gear, from: State, max = 14): { turns: number; how: Pass[][] } | null {
  interface Node { s: State; up: Node | null; how: Pass[] } let edge: Node[] = [{ s: from, up: null, how: [] }];
  for (let d = 1; d <= max; d++) { const by = new Map<number, Node[]>(); for (const e of edge) for (const w of ways(e.s.at, e.s.shaky)) { const s = act(n, q, { ...e.s, at: w.at }), nd: Node = { s, up: e, how: w.how }; if (s.foe === 0) { const how: Pass[][] = []; for (let x: Node | null = nd; x?.up; x = x.up) how.unshift(x.how); return { turns: d, how }; } if (lost(s)) continue; const k = w.at[0] + 4 * w.at[1] + 16 * w.at[2] + 64 * w.at[3], l = by.get(k) ?? []; if (l.some((o) => o.s.foe <= s.foe && o.s.life.every((v, i) => v >= s.life[i]) && o.s.shaky.every((v, i) => !v || s.shaky[i]))) continue; by.set(k, [...l.filter((o) => !(s.foe <= o.s.foe && s.life.every((v, i) => v >= o.s.life[i]) && s.shaky.every((v, i) => !v || o.s.shaky[i]))), nd]); } edge = [...by.values()].flat(); if (!edge.length) return null; } return null;
}
export const reward = (n: number, s: State, again: boolean): number => Math.round((20 + 4 * n + Math.floor(s.life.reduce((a, b) => a + b, 0) / 4)) * (again ? 0.5 : 1)), comfort = (n: number): number => 5 + n;
