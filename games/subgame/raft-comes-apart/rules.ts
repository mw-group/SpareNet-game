// The river, the raft and the guests: what may be done, what a stretch of water does to a raft, and the best way down. No pictures here.
export type Wood = 'pine' | 'oak' | 'bamboo';
export const WOODS: Wood[] = ['pine', 'oak', 'bamboo'];
export const LIFT: Record<Wood, number> = { pine: 2, oak: 1, bamboo: 3 };
export const MOST = 9;
/** gorge: at most n = wide × long logs. lake: at least n logs that are not bamboo. shoal: at least n of lift to spare. reef: n oaks in front, or something breaks. */
export interface Water { kind: 'gorge' | 'lake' | 'shoal' | 'reef'; n: number; w?: number; l?: number }
export interface Way { to: number; water: Water[] }
export interface Guest { from: number; to: number; weight: number; bells: number; who: number }
export interface River { days: number; best: number; goal: number; woods: Wood[][]; ways: Way[][]; guests: Guest[] }
export interface State { at: number; day: number; pine: number; oak: number; bamboo: number; aboard: number[]; bells: number; rung: number[]; cuts: number }
export type Why = { kind: 'wide' | 'small' | 'lift' | 'seat' | 'reef' | 'day'; n: number };
export interface Trip { ok: boolean; why?: Why; pine: number; oak: number; bamboo: number; broken: { pine: number; bamboo: number }[] }

export const begin = (): State => ({ at: 0, day: 0, pine: 3, oak: 1, bamboo: 0, aboard: [], bells: 0, rung: [], cuts: 0 });
export const copy = (s: State): State => ({ ...s, aboard: s.aboard.slice(), rung: s.rung.slice() });
type Logs = { pine: number; oak: number; bamboo: number };
export const cells = (s: Logs): number => s.pine + s.oak + s.bamboo;
export const lift = (s: Logs): number => s.pine * 2 + s.oak + s.bamboo * 3;
export const load = (r: River, s: State): number => 1 + s.aboard.reduce((n, g) => n + r.guests[g].weight, 0);
/** Lift that is left over: how high the raft swims. */
export const spare = (r: River, s: State): number => lift(s) - load(r, s);
export const seats = (s: State): number => cells(s) - 1 - s.aboard.length;

/** What the water of a way would do to the raft as it is now. */
export function trip(r: River, s: State, way: Way): Trip {
  const t: Trip = { ok: true, pine: s.pine, oak: s.oak, bamboo: s.bamboo, broken: [] }, heavy = load(r, s), need = 1 + s.aboard.length;
  const no = (kind: Why['kind'], n: number): Trip => ({ ...t, ok: false, why: { kind: kind, n: n } });
  if (cells(t) < need) return no('seat', need - cells(t));
  if (lift(t) < heavy) return no('lift', heavy - lift(t));
  for (const w of way.water) {
    if (w.kind === 'gorge' && cells(t) > w.n) return no('wide', cells(t) - w.n);
    if (w.kind === 'lake' && t.pine + t.oak < w.n) return no('small', w.n - t.pine - t.oak);
    if (w.kind === 'shoal' && lift(t) - heavy < w.n) return no('lift', w.n + heavy - lift(t));
    if (w.kind === 'reef' && t.oak < w.n) {
      const lost = w.n - t.oak;
      if (t.pine < lost) return no('reef', lost - t.pine);
      t.broken.push({ pine: lost, bamboo: t.bamboo }); t.pine -= lost; t.bamboo = 0;
      if (cells(t) < need) return no('seat', need - cells(t));
      if (lift(t) < heavy) return no('lift', heavy - lift(t));
    } else t.broken.push({ pine: 0, bamboo: 0 });
  }
  if (s.day >= r.days) return no('day', 1);
  return t;
}

const reachable = new WeakMap<River, boolean[][]>();
/** From where one can still come to where. */
export function reach(r: River): boolean[][] {
  let m = reachable.get(r);
  if (!m) { m = r.ways.map((_w, i) => r.ways.map((_v, k) => k === i)); for (let i = r.ways.length - 1; i >= 0; i--) for (const w of r.ways[i]) m[w.to].forEach((v, k) => { if (v) m![i][k] = true; }); reachable.set(r, m); }
  return m;
}
export interface Arrival { state: State; rang: number[]; off: number[] }
export function go(r: River, s: State, way: Way): Arrival | null {
  const t = trip(r, s, way);
  if (!t.ok) return null;
  const n = copy(s), can = reach(r)[way.to], rang = s.aboard.filter((g) => r.guests[g].to === way.to), off = s.aboard.filter((g) => !can[r.guests[g].to]);
  n.at = way.to; n.day++; n.cuts = 0; n.pine = t.pine; n.oak = t.oak; n.bamboo = t.bamboo;
  n.aboard = s.aboard.filter((g) => !rang.includes(g) && !off.includes(g)); n.rung.push(...rang); n.bells += rang.reduce((a, g) => a + r.guests[g].bells, 0);
  return { state: n, rang: rang, off: off };
}
export function cut(r: River, s: State, wood: Wood): State | null { if (s.cuts >= 2 || s.day >= r.days || cells(s) >= MOST || !r.woods[s.at].includes(wood)) return null; const n = copy(s); n[wood]++; n.cuts++; n.day++; return n; }
export function untie(s: State, wood: Wood): State | null { if (s[wood] < 1 || cells(s) <= 1) return null; const n = copy(s); n[wood]--; return n; }
export const waiting = (r: River, s: State): number[] => r.guests.map((_g, i) => i).filter((i) => r.guests[i].from === s.at && !s.aboard.includes(i));
export function board(r: River, s: State, g: number): State | null { if (r.guests[g].from !== s.at || s.aboard.includes(g)) return null; const n = copy(s); n.aboard.push(g); return n; }

// ───────── Looking for the best way ─────────

export interface Step { cuts: Wood[]; leave: Logs; board: number[]; to: number }
const LISTS: Record<string, Wood[][]> = {};
function cutLists(w: Wood[]): Wood[][] { const k = w.join(); if (!LISTS[k]) { const l: Wood[][] = [[]]; for (const a of w) l.push([a]); w.forEach((a, i) => w.slice(i).forEach((b) => l.push([a, b]))); LISTS[k] = l; } return LISTS[k]; }
function subsets(list: number[]): number[][] { return list.reduce<number[][]>((a, g) => [...a, ...a.map((x) => [...x, g])], [[]]); }

export class Pilot {
  private memo = new Map<string, number>();
  private pick = new Map<string, Step>();
  constructor(readonly r: River) {}
  private key(s: State): string { return s.at + '.' + s.day + '.' + s.pine + s.oak + s.bamboo + s.cuts + '.' + s.aboard.slice().sort((a, b) => a - b).join('_'); }
  /** The most bells still to come if the sea is reached; -1 when it cannot be. */
  best(s: State): number {
    const { r } = this, end = r.ways.length - 1;
    if (s.at === end) return 0;
    const k = this.key(s), old = this.memo.get(k);
    if (old !== undefined) return old;
    let top = -1, how: Step | null = null;
    const left = r.days - s.day, free = waiting(r, s);
    if (left > 0) for (const c of cutLists(r.woods[s.at])) {
      if (c.length + s.cuts > 2 || c.length >= left) continue;
      const have = { pine: s.pine, oak: s.oak, bamboo: s.bamboo }; for (const w of c) have[w]++;
      for (const add of subsets(free)) {
        const on = [...s.aboard, ...add], heavy = 1 + on.reduce((n, g) => n + r.guests[g].weight, 0), need = 1 + on.length;
        if (need > MOST) continue;
        for (let p = have.pine; p >= 0; p--) for (let o = have.oak; o >= 0; o--) for (let b = have.bamboo; b >= 0; b--) {
          const n = p + o + b; if (n > MOST || n < need || p * 2 + o + b * 3 < heavy) continue;
          const now: State = { at: s.at, day: s.day + c.length, pine: p, oak: o, bamboo: b, aboard: on, bells: 0, rung: [], cuts: 0 };
          for (const w of r.ways[s.at]) {
            if (this.limit(w.to) > left - c.length - 1) continue;
            const a = go(r, now, w); if (!a) continue;
            const v = this.best(a.state); if (v < 0) continue;
            if (v + a.state.bells > top) { top = v + a.state.bells; how = { cuts: c, leave: { pine: have.pine - p, oak: have.oak - o, bamboo: have.bamboo - b }, board: add, to: w.to }; }
          }
        }
      }
    }
    this.memo.set(k, top); if (how) this.pick.set(k, how);
    return top;
  }
  private far: number[] | null = null;
  /** Fewest days from a landing to the sea. */
  private limit(at: number): number { if (!this.far) { const f = this.far = this.r.ways.map(() => 0); for (let i = f.length - 2; i >= 0; i--) f[i] = 1 + Math.min(...this.r.ways[i].map((w) => f[w.to])); } return this.far[at]; }
  step(s: State): Step | null { return this.best(s) < 0 ? null : this.pick.get(this.key(s)) ?? null; }
}
/** Is there anything at all that would let the raft leave this landing? */
export function stuck(r: River, s: State): boolean {
  if (s.at === r.ways.length - 1) return false;
  for (const c of cutLists(r.woods[s.at])) {
    if (c.length + s.cuts > 2 || s.day + c.length >= r.days) continue;
    const h = { pine: s.pine, oak: s.oak, bamboo: s.bamboo }; for (const w of c) h[w]++;
    // Guests taken on here may be left again; the ones from before may not.
    const on = s.aboard.filter((g) => r.guests[g].from !== s.at);
    for (let p = h.pine; p >= 0; p--) for (let o = h.oak; o >= 0; o--) for (let b = h.bamboo; b >= 0; b--) if (p + o + b <= MOST && p + o + b > 0 && r.ways[s.at].some((w) => trip(r, { ...s, day: s.day + c.length, pine: p, oak: o, bamboo: b, aboard: on }, w).ok)) return false;
  }
  return true;
}
